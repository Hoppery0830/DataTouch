#ifndef __SIXAXIS_H__
#define __SIXAXIS_H__

#ifdef __cplusplus
extern "C" {
#endif

#include "stm32f4xx_hal.h"
#include <stdbool.h>
#include <stdint.h>

typedef enum
{
  SIXAXIS_MODE_UNKNOWN = 0,
  SIXAXIS_MODE_ACTIVE  = 1,
  SIXAXIS_MODE_MODBUS  = 2
} SixAxis_Mode_t;

typedef struct
{
  float fx_n;
  float fy_n;
  float fz_n;
  float mx_nm;
  float my_nm;
  float mz_nm;
  uint32_t timestamp_ms;
  uint32_t frame_count;
  SixAxis_Mode_t source_mode;
  bool valid;
} SixAxis_Data_t;

typedef struct
{
  uint32_t valid_frames;
  uint32_t crc_errors;
  uint32_t uart_errors;
  uint32_t ring_overflows;
  SixAxis_Mode_t detected_mode;
} SixAxis_Stats_t;

void SixAxis_Init(UART_HandleTypeDef *sensor_uart,
                  GPIO_TypeDef *de_port,
                  uint16_t de_pin);
HAL_StatusTypeDef SixAxis_Start(void);
void SixAxis_Process(void);
bool SixAxis_GetLatest(SixAxis_Data_t *data);
void SixAxis_GetStats(SixAxis_Stats_t *stats);

void SixAxis_OnRxEvent(uint16_t size);
void SixAxis_OnUartError(void);

HAL_StatusTypeDef SixAxis_RequestAll(void);
HAL_StatusTypeDef SixAxis_SendZeroCommand(void);

uint16_t SixAxis_CRC16_Modbus(const uint8_t *data, uint16_t length);

#ifdef __cplusplus
}
#endif

#endif
