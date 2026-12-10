/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Six-axis force sensor + ADXL335 integrated acquisition.
  ******************************************************************************
  */
/* USER CODE END Header */

#include "main.h"
#include "adc.h"
#include "dma.h"
#include "tim.h"
#include "usart.h"
#include "gpio.h"

/* USER CODE BEGIN Includes */
#include "adxl335.h"
#include "sixaxis.h"
#include <stdio.h>
#include <string.h>
/* USER CODE END Includes */

/* USER CODE BEGIN PD */
#define ADXL_CHANNEL_COUNT          3U
#define ADXL_SAMPLE_RATE_HZ         10000U
#define ADXL_BLOCK_FRAMES           100U
#define ADXL_DMA_FRAMES             (ADXL_BLOCK_FRAMES * 2U)
#define ADXL_DMA_ITEMS              (ADXL_DMA_FRAMES * ADXL_CHANNEL_COUNT)
#define ADXL_HALF_ITEMS             (ADXL_BLOCK_FRAMES * ADXL_CHANNEL_COUNT)
#define ADXL_AVERAGE_SENS_RAW_G     416.78f

/* Static zero captured from integrated_force_20261002_193308.csv.
 * These values are valid for the present sensor mounting and unloaded state. */
#define SIXAXIS_ZERO_FX_N           (-28.049325f)
#define SIXAXIS_ZERO_FY_N           (-16.380930f)
#define SIXAXIS_ZERO_FZ_N           (-3.449119f)

#define ADXL_FLAG_FIRST_HALF        0x01U
#define ADXL_FLAG_SECOND_HALF       0x02U
/* USER CODE END PD */

/* USER CODE BEGIN PV */
__ALIGN_BEGIN static uint16_t adc_dma_buffer[ADXL_DMA_ITEMS] __ALIGN_END;
static volatile uint8_t adxl_ready_flags = 0U;
static volatile uint32_t adxl_dma_overruns = 0U;
static volatile uint32_t adxl_adc_errors = 0U;
static uint32_t adxl_block_count = 0U;
static char uart_text[128];
/* USER CODE END PV */

void SystemClock_Config(void);

/* USER CODE BEGIN PFP */
static void UART_SendText(const char *text);
static int32_t RoundToInt(float value);
static uint32_t IntegerSqrt64(uint64_t value);
static void ProcessAndSendAdxlBlock(uint32_t start_item);
static void SendSixAxisIfNew(void);
static void SendStatusOncePerSecond(void);
/* USER CODE END PFP */

/* USER CODE BEGIN 0 */
static void UART_SendText(const char *text)
{
  (void)HAL_UART_Transmit(&huart1,
                          (uint8_t *)text,
                          (uint16_t)strlen(text),
                          100U);
}

static int32_t RoundToInt(float value)
{
  if (value >= 0.0f)
  {
    return (int32_t)(value + 0.5f);
  }
  return (int32_t)(value - 0.5f);
}

/* Integer square root: avoids depending on floating-point printf/math output. */
static uint32_t IntegerSqrt64(uint64_t value)
{
  uint64_t bit = (uint64_t)1U << 62;
  uint64_t result = 0U;

  while (bit > value)
  {
    bit >>= 2U;
  }

  while (bit != 0U)
  {
    if (value >= result + bit)
    {
      value -= result + bit;
      result = (result >> 1U) + bit;
    }
    else
    {
      result >>= 1U;
    }
    bit >>= 2U;
  }

  return (uint32_t)result;
}

/*
 * ADC still samples every axis at 10 kHz. Every 100 frames (10 ms), send:
 * A,time_ms,ax_mg,ay_mg,az_mg,vibration_rms_mg,block_count
 */
static void ProcessAndSendAdxlBlock(uint32_t start_item)
{
  uint32_t frame;
  uint32_t offset;
  uint64_t sum_x = 0U;
  uint64_t sum_y = 0U;
  uint64_t sum_z = 0U;
  uint64_t sum_deviation_sq = 0U;
  uint32_t mean_x;
  uint32_t mean_y;
  uint32_t mean_z;
  uint64_t mean_deviation_sq;
  uint64_t rms_mg_sq;
  uint32_t rms_mg;
  ADXL335_Data_t data;
  int32_t ax_mg;
  int32_t ay_mg;
  int32_t az_mg;
  int length;

  for (frame = 0U; frame < ADXL_BLOCK_FRAMES; ++frame)
  {
    offset = start_item + frame * ADXL_CHANNEL_COUNT;
    sum_x += adc_dma_buffer[offset];
    sum_y += adc_dma_buffer[offset + 1U];
    sum_z += adc_dma_buffer[offset + 2U];
  }

  mean_x = (uint32_t)(sum_x / ADXL_BLOCK_FRAMES);
  mean_y = (uint32_t)(sum_y / ADXL_BLOCK_FRAMES);
  mean_z = (uint32_t)(sum_z / ADXL_BLOCK_FRAMES);

  for (frame = 0U; frame < ADXL_BLOCK_FRAMES; ++frame)
  {
    int32_t dx;
    int32_t dy;
    int32_t dz;

    offset = start_item + frame * ADXL_CHANNEL_COUNT;
    dx = (int32_t)adc_dma_buffer[offset] - (int32_t)mean_x;
    dy = (int32_t)adc_dma_buffer[offset + 1U] - (int32_t)mean_y;
    dz = (int32_t)adc_dma_buffer[offset + 2U] - (int32_t)mean_z;
    sum_deviation_sq += (uint64_t)(dx * dx);
    sum_deviation_sq += (uint64_t)(dy * dy);
    sum_deviation_sq += (uint64_t)(dz * dz);
  }

  mean_deviation_sq = sum_deviation_sq / ADXL_BLOCK_FRAMES;
  rms_mg_sq = (uint64_t)((float)mean_deviation_sq *
                          (1000000.0f /
                           (ADXL_AVERAGE_SENS_RAW_G *
                            ADXL_AVERAGE_SENS_RAW_G)));
  rms_mg = IntegerSqrt64(rms_mg_sq);

  ADXL335_ConvertRaw((uint16_t)mean_x,
                     (uint16_t)mean_y,
                     (uint16_t)mean_z,
                     &data);
  ax_mg = ADXL335_GToMg(data.accel_x_g);
  ay_mg = ADXL335_GToMg(data.accel_y_g);
  az_mg = ADXL335_GToMg(data.accel_z_g);
  adxl_block_count++;

  length = snprintf(uart_text,
                    sizeof(uart_text),
                    "A,%lu,%ld,%ld,%ld,%lu,%lu\r\n",
                    (unsigned long)HAL_GetTick(),
                    (long)ax_mg,
                    (long)ay_mg,
                    (long)az_mg,
                    (unsigned long)rms_mg,
                    (unsigned long)adxl_block_count);
  if (length > 0)
  {
    (void)HAL_UART_Transmit(&huart1,
                            (uint8_t *)uart_text,
                            (uint16_t)length,
                            100U);
  }
}

static void SendSixAxisIfNew(void)
{
  static uint32_t last_frame_count = 0U;
  SixAxis_Data_t data;
  float fx_zeroed;
  float fy_zeroed;
  float fz_zeroed;
  int length;

  if (!SixAxis_GetLatest(&data) ||
      (data.frame_count == last_frame_count))
  {
    return;
  }

  last_frame_count = data.frame_count;
  fx_zeroed = data.fx_n - SIXAXIS_ZERO_FX_N;
  fy_zeroed = data.fy_n - SIXAXIS_ZERO_FY_N;
  fz_zeroed = data.fz_n - SIXAXIS_ZERO_FZ_N;
  length = snprintf(uart_text,
                    sizeof(uart_text),
                    "F,%lu,%ld,%ld,%ld,%ld,%ld,%ld,%s,%lu\r\n",
                    (unsigned long)data.timestamp_ms,
                    (long)RoundToInt(fx_zeroed * 1000.0f),
                    (long)RoundToInt(fy_zeroed * 1000.0f),
                    (long)RoundToInt(fz_zeroed * 1000.0f),
                    (long)RoundToInt(data.mx_nm * 1000.0f),
                    (long)RoundToInt(data.my_nm * 1000.0f),
                    (long)RoundToInt(data.mz_nm * 1000.0f),
                    (data.source_mode == SIXAXIS_MODE_ACTIVE) ? "ACTIVE" :
                    (data.source_mode == SIXAXIS_MODE_MODBUS) ? "MODBUS" :
                                                                "UNKNOWN",
                    (unsigned long)data.frame_count);
  if (length > 0)
  {
    (void)HAL_UART_Transmit(&huart1,
                            (uint8_t *)uart_text,
                            (uint16_t)length,
                            100U);
  }
}

static void SendStatusOncePerSecond(void)
{
  static uint32_t last_status_ms = 0U;
  uint32_t now = HAL_GetTick();
  SixAxis_Stats_t stats;
  int length;

  if ((uint32_t)(now - last_status_ms) < 1000U)
  {
    return;
  }
  last_status_ms = now;
  SixAxis_GetStats(&stats);

  length = snprintf(uart_text,
                    sizeof(uart_text),
                    "S,%lu,%lu,%lu,%lu,%lu,%lu,%lu\r\n",
                    (unsigned long)now,
                    (unsigned long)stats.valid_frames,
                    (unsigned long)stats.crc_errors,
                    (unsigned long)stats.uart_errors,
                    (unsigned long)stats.ring_overflows,
                    (unsigned long)adxl_dma_overruns,
                    (unsigned long)adxl_adc_errors);
  if (length > 0)
  {
    (void)HAL_UART_Transmit(&huart1,
                            (uint8_t *)uart_text,
                            (uint16_t)length,
                            100U);
  }
}

void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    if ((adxl_ready_flags & ADXL_FLAG_FIRST_HALF) != 0U)
    {
      adxl_dma_overruns++;
    }
    adxl_ready_flags |= ADXL_FLAG_FIRST_HALF;
  }
}

void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    if ((adxl_ready_flags & ADXL_FLAG_SECOND_HALF) != 0U)
    {
      adxl_dma_overruns++;
    }
    adxl_ready_flags |= ADXL_FLAG_SECOND_HALF;
  }
}

void HAL_ADC_ErrorCallback(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    adxl_adc_errors++;
  }
}

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t size)
{
  if (huart->Instance == USART3)
  {
    SixAxis_OnRxEvent(size);
  }
}

void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART3)
  {
    SixAxis_OnUartError();
  }
}
/* USER CODE END 0 */

int main(void)
{
  /* USER CODE BEGIN 1 */
  uint32_t last_led_ms = 0U;
  /* USER CODE END 1 */

  HAL_Init();

  /* USER CODE BEGIN Init */
  /* USER CODE END Init */

  SystemClock_Config();

  /* USER CODE BEGIN SysInit */
  /* USER CODE END SysInit */

  MX_GPIO_Init();
  MX_DMA_Init();
  MX_ADC1_Init();
  MX_USART1_UART_Init();
  MX_USART3_UART_Init();
  MX_TIM2_Init();

  /* USER CODE BEGIN 2 */
  ADXL335_Init(3.3f);
  SixAxis_Init(&huart3, RS485_DE_GPIO_Port, RS485_DE_Pin);

  UART_SendText("\r\nINTEGRATED_READY\r\n");
  UART_SendText("PC_UART=115200; SIXAXIS_UART=460800; ADXL_ADC=10000Hz/axis\r\n");
  UART_SendText("F,time_ms,Fx_mN,Fy_mN,Fz_mN,Mx_mNm,My_mNm,Mz_mNm,mode,frames\r\n");
  UART_SendText("A,time_ms,ax_mg,ay_mg,az_mg,vibration_rms_mg,blocks\r\n");

  if (SixAxis_Start() != HAL_OK)
  {
    Error_Handler();
  }

  if (HAL_ADC_Start_DMA(&hadc1,
                        (uint32_t *)adc_dma_buffer,
                        ADXL_DMA_ITEMS) != HAL_OK)
  {
    Error_Handler();
  }

  if (HAL_TIM_Base_Start(&htim2) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE END 2 */

  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    uint8_t flags;

    SixAxis_Process();
    SendSixAxisIfNew();

    __disable_irq();
    flags = adxl_ready_flags;
    adxl_ready_flags = 0U;
    __enable_irq();

    if ((flags & ADXL_FLAG_FIRST_HALF) != 0U)
    {
      ProcessAndSendAdxlBlock(0U);
    }
    if ((flags & ADXL_FLAG_SECOND_HALF) != 0U)
    {
      ProcessAndSendAdxlBlock(ADXL_HALF_ITEMS);
    }

    SendStatusOncePerSecond();

    if ((uint32_t)(HAL_GetTick() - last_led_ms) >= 500U)
    {
      SixAxis_Data_t latest;
      last_led_ms = HAL_GetTick();
      if (SixAxis_GetLatest(&latest))
      {
        HAL_GPIO_TogglePin(STATUS_LED_GPIO_Port, STATUS_LED_Pin);
      }
    }
  }
  /* USER CODE END 3 */
}

void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSI;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_NONE;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK |
                               RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_HSI;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV1;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_0) != HAL_OK)
  {
    Error_Handler();
  }
}

void Error_Handler(void)
{
  __disable_irq();
  while (1)
  {
  }
}

#ifdef USE_FULL_ASSERT
void assert_failed(uint8_t *file, uint32_t line)
{
  (void)file;
  (void)line;
}
#endif /* USE_FULL_ASSERT */
