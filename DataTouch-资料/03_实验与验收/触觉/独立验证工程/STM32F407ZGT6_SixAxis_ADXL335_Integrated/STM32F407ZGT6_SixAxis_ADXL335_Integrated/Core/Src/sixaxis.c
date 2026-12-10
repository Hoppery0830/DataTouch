#include "sixaxis.h"

#include <string.h>

#define SIXAXIS_DMA_RX_SIZE           128U
#define SIXAXIS_RING_SIZE             1024U
#define SIXAXIS_PARSE_SIZE            64U
#define SIXAXIS_ACTIVE_FRAME_SIZE     28U
#define SIXAXIS_MODBUS_FRAME_SIZE     29U
#define SIXAXIS_AUTO_LISTEN_MS        2000U
#define SIXAXIS_MODBUS_POLL_MS        10U

static UART_HandleTypeDef *s_uart;
static GPIO_TypeDef *s_de_port;
static uint16_t s_de_pin;

static uint8_t s_dma_rx[SIXAXIS_DMA_RX_SIZE];
static uint8_t s_ring[SIXAXIS_RING_SIZE];
static volatile uint16_t s_ring_head;
static volatile uint16_t s_ring_tail;

static uint8_t s_parse[SIXAXIS_PARSE_SIZE];
static uint16_t s_parse_length;

static SixAxis_Data_t s_latest;
static SixAxis_Stats_t s_stats;
static uint32_t s_start_ms;
static uint32_t s_last_poll_ms;

static const uint8_t s_read_all_command[8] =
{
  0x01U, 0x03U, 0x00U, 0x03U, 0x00U, 0x0CU, 0xB5U, 0xCFU
};

static const uint8_t s_zero_command[8] =
{
  0x01U, 0x06U, 0x00U, 0x0EU, 0x00U, 0x00U, 0xE8U, 0x09U
};

uint16_t SixAxis_CRC16_Modbus(const uint8_t *data, uint16_t length)
{
  uint16_t crc = 0xFFFFU;
  uint16_t i;
  uint8_t bit;

  for (i = 0U; i < length; ++i)
  {
    crc ^= data[i];
    for (bit = 0U; bit < 8U; ++bit)
    {
      if ((crc & 0x0001U) != 0U)
      {
        crc = (uint16_t)((crc >> 1U) ^ 0xA001U);
      }
      else
      {
        crc >>= 1U;
      }
    }
  }

  return crc;
}

static bool frame_crc_is_valid(const uint8_t *frame, uint16_t length)
{
  uint16_t expected;
  uint16_t received;

  if (length < 3U)
  {
    return false;
  }

  expected = SixAxis_CRC16_Modbus(frame, (uint16_t)(length - 2U));
  received = (uint16_t)frame[length - 2U]
           | (uint16_t)((uint16_t)frame[length - 1U] << 8U);
  return expected == received;
}

static float read_float_little_endian(const uint8_t *bytes)
{
  float value;
  uint8_t ordered[4];

  ordered[0] = bytes[0];
  ordered[1] = bytes[1];
  ordered[2] = bytes[2];
  ordered[3] = bytes[3];
  memcpy(&value, ordered, sizeof(value));
  return value;
}

static void publish_values(const uint8_t *payload, SixAxis_Mode_t mode)
{
  s_latest.fx_n = read_float_little_endian(&payload[0]);
  s_latest.fy_n = read_float_little_endian(&payload[4]);
  s_latest.fz_n = read_float_little_endian(&payload[8]);
  s_latest.mx_nm = read_float_little_endian(&payload[12]);
  s_latest.my_nm = read_float_little_endian(&payload[16]);
  s_latest.mz_nm = read_float_little_endian(&payload[20]);
  s_latest.timestamp_ms = HAL_GetTick();
  s_latest.frame_count++;
  s_latest.source_mode = mode;
  s_latest.valid = true;

  s_stats.valid_frames++;
  s_stats.detected_mode = mode;
}

static void remove_parse_bytes(uint16_t count)
{
  if (count >= s_parse_length)
  {
    s_parse_length = 0U;
    return;
  }

  memmove(s_parse, &s_parse[count], (size_t)(s_parse_length - count));
  s_parse_length = (uint16_t)(s_parse_length - count);
}

static void parse_available_bytes(void)
{
  for (;;)
  {
    if (s_parse_length == 0U)
    {
      return;
    }

    /* Active-send frame: 53 54 + six little-endian floats + CRC16. */
    if (s_parse[0] == 0x53U)
    {
      if (s_parse_length == 1U)
      {
        return;
      }
      if (s_parse[1] == 0x54U)
      {
        if (s_parse_length < SIXAXIS_ACTIVE_FRAME_SIZE)
        {
          return;
        }
        if (frame_crc_is_valid(s_parse, SIXAXIS_ACTIVE_FRAME_SIZE))
        {
          publish_values(&s_parse[2], SIXAXIS_MODE_ACTIVE);
          remove_parse_bytes(SIXAXIS_ACTIVE_FRAME_SIZE);
        }
        else
        {
          s_stats.crc_errors++;
          remove_parse_bytes(1U);
        }
        continue;
      }
    }

    /* Modbus response: ID=1, function=03, byte count=24, data, CRC16. */
    if (s_parse[0] == 0x01U)
    {
      if (s_parse_length < 3U)
      {
        return;
      }
      if ((s_parse[1] == 0x03U) && (s_parse[2] == 0x18U))
      {
        if (s_parse_length < SIXAXIS_MODBUS_FRAME_SIZE)
        {
          return;
        }
        if (frame_crc_is_valid(s_parse, SIXAXIS_MODBUS_FRAME_SIZE))
        {
          publish_values(&s_parse[3], SIXAXIS_MODE_MODBUS);
          remove_parse_bytes(SIXAXIS_MODBUS_FRAME_SIZE);
        }
        else
        {
          s_stats.crc_errors++;
          remove_parse_bytes(1U);
        }
        continue;
      }
    }

    remove_parse_bytes(1U);
  }
}

static void feed_parser(uint8_t byte)
{
  if (s_parse_length >= SIXAXIS_PARSE_SIZE)
  {
    remove_parse_bytes(1U);
  }
  s_parse[s_parse_length++] = byte;
  parse_available_bytes();
}

static HAL_StatusTypeDef start_receive_dma(void)
{
  HAL_StatusTypeDef result;

  result = HAL_UARTEx_ReceiveToIdle_DMA(s_uart, s_dma_rx, SIXAXIS_DMA_RX_SIZE);
  if ((result == HAL_OK) && (s_uart->hdmarx != NULL))
  {
    __HAL_DMA_DISABLE_IT(s_uart->hdmarx, DMA_IT_HT);
  }
  return result;
}

static HAL_StatusTypeDef transmit_rs485(const uint8_t *data, uint16_t length)
{
  HAL_StatusTypeDef result;

  HAL_GPIO_WritePin(s_de_port, s_de_pin, GPIO_PIN_SET);
  result = HAL_UART_Transmit(s_uart, (uint8_t *)data, length, 100U);
  if (result == HAL_OK)
  {
    while (__HAL_UART_GET_FLAG(s_uart, UART_FLAG_TC) == RESET)
    {
    }
  }
  HAL_GPIO_WritePin(s_de_port, s_de_pin, GPIO_PIN_RESET);
  return result;
}

void SixAxis_Init(UART_HandleTypeDef *sensor_uart,
                  GPIO_TypeDef *de_port,
                  uint16_t de_pin)
{
  s_uart = sensor_uart;
  s_de_port = de_port;
  s_de_pin = de_pin;
  s_ring_head = 0U;
  s_ring_tail = 0U;
  s_parse_length = 0U;
  memset(&s_latest, 0, sizeof(s_latest));
  memset(&s_stats, 0, sizeof(s_stats));
  s_start_ms = HAL_GetTick();
  s_last_poll_ms = s_start_ms;
  HAL_GPIO_WritePin(s_de_port, s_de_pin, GPIO_PIN_RESET);
}

HAL_StatusTypeDef SixAxis_Start(void)
{
  return start_receive_dma();
}

void SixAxis_OnRxEvent(uint16_t size)
{
  uint16_t i;

  if (size > SIXAXIS_DMA_RX_SIZE)
  {
    size = SIXAXIS_DMA_RX_SIZE;
  }

  for (i = 0U; i < size; ++i)
  {
    uint16_t next = (uint16_t)((s_ring_head + 1U) % SIXAXIS_RING_SIZE);
    if (next == s_ring_tail)
    {
      s_stats.ring_overflows++;
      break;
    }
    s_ring[s_ring_head] = s_dma_rx[i];
    s_ring_head = next;
  }

  (void)start_receive_dma();
}

void SixAxis_OnUartError(void)
{
  s_stats.uart_errors++;
  (void)HAL_UART_AbortReceive(s_uart);
  (void)start_receive_dma();
}

HAL_StatusTypeDef SixAxis_RequestAll(void)
{
  return transmit_rs485(s_read_all_command, sizeof(s_read_all_command));
}

HAL_StatusTypeDef SixAxis_SendZeroCommand(void)
{
  return transmit_rs485(s_zero_command, sizeof(s_zero_command));
}

void SixAxis_Process(void)
{
  uint32_t now;

  while (s_ring_tail != s_ring_head)
  {
    uint8_t byte = s_ring[s_ring_tail];
    s_ring_tail = (uint16_t)((s_ring_tail + 1U) % SIXAXIS_RING_SIZE);
    feed_parser(byte);
  }

  now = HAL_GetTick();

  /* Auto mode: listen first.  If no active frame arrives, try Modbus polling.
   * Once active-send mode is detected, no queries are transmitted. */
  if ((s_stats.detected_mode != SIXAXIS_MODE_ACTIVE) &&
      ((uint32_t)(now - s_start_ms) >= SIXAXIS_AUTO_LISTEN_MS) &&
      ((uint32_t)(now - s_last_poll_ms) >= SIXAXIS_MODBUS_POLL_MS))
  {
    s_last_poll_ms = now;
    (void)SixAxis_RequestAll();
  }
}

bool SixAxis_GetLatest(SixAxis_Data_t *data)
{
  if ((data == NULL) || !s_latest.valid)
  {
    return false;
  }

  *data = s_latest;
  return true;
}

void SixAxis_GetStats(SixAxis_Stats_t *stats)
{
  if (stats != NULL)
  {
    *stats = s_stats;
  }
}
