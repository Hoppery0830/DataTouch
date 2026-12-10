#ifndef ADXL335_H
#define ADXL335_H

#include <stdint.h>

/*
 * ADXL335 connection and ADC1 DMA scan order (STM32F407ZGT6):
 *   Rank 1: PC0 / ADC1_IN10 / XOUT
 *   Rank 2: PC1 / ADC1_IN11 / YOUT
 *   Rank 3: PC2 / ADC1_IN12 / ZOUT
 *
 * Hardware filter: CX = CY = CZ = 10 nF, about 500 Hz bandwidth.
 * Acquisition: TIM2 TRGO, 10 kHz per axis, ADC1 scan + DMA.
 */

typedef struct
{
    float x_zero_raw;
    float y_zero_raw;
    float z_zero_raw;
    float x_sensitivity_raw_per_g;
    float y_sensitivity_raw_per_g;
    float z_sensitivity_raw_per_g;
} ADXL335_Calibration_t;

typedef struct
{
    uint16_t raw_x;
    uint16_t raw_y;
    uint16_t raw_z;
    float voltage_x;
    float voltage_y;
    float voltage_z;
    float accel_x_g;
    float accel_y_g;
    float accel_z_g;
} ADXL335_Data_t;

void ADXL335_Init(float adc_reference_v);
void ADXL335_SetCalibration(const ADXL335_Calibration_t *calibration);
void ADXL335_ConvertRaw(uint16_t raw_x,
                        uint16_t raw_y,
                        uint16_t raw_z,
                        ADXL335_Data_t *data);
int32_t ADXL335_GToMg(float acceleration_g);

#endif /* ADXL335_H */
