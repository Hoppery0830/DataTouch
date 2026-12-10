#include "adxl335.h"

#define ADXL335_ADC_FULL_SCALE  4095.0f

/*
 * Six-position static calibration measured again with the current hardware:
 * CX = CY = CZ = 10 nF, TIM2-triggered ADC + DMA, 10 kHz per axis.
 * Keep these measured values instead of nominal 1.65 V / 330 mV/g values.
 * Formula: acceleration_g = (raw_adc - zero_raw) / sensitivity_raw_per_g
 */
static ADXL335_Calibration_t s_calibration =
{
    1972.83f, 1980.44f, 1969.37f,
    417.19f,  416.32f,  416.84f
};

static float s_adc_reference_v = 3.3f;

void ADXL335_Init(float adc_reference_v)
{
    if (adc_reference_v > 0.1f)
    {
        s_adc_reference_v = adc_reference_v;
    }
}

void ADXL335_SetCalibration(const ADXL335_Calibration_t *calibration)
{
    if ((calibration != 0) &&
        (calibration->x_sensitivity_raw_per_g > 0.1f) &&
        (calibration->y_sensitivity_raw_per_g > 0.1f) &&
        (calibration->z_sensitivity_raw_per_g > 0.1f))
    {
        s_calibration = *calibration;
    }
}

void ADXL335_ConvertRaw(uint16_t raw_x,
                        uint16_t raw_y,
                        uint16_t raw_z,
                        ADXL335_Data_t *data)
{
    if (data == 0)
    {
        return;
    }

    data->raw_x = raw_x;
    data->raw_y = raw_y;
    data->raw_z = raw_z;

    data->voltage_x = ((float)raw_x * s_adc_reference_v) /
                      ADXL335_ADC_FULL_SCALE;
    data->voltage_y = ((float)raw_y * s_adc_reference_v) /
                      ADXL335_ADC_FULL_SCALE;
    data->voltage_z = ((float)raw_z * s_adc_reference_v) /
                      ADXL335_ADC_FULL_SCALE;

    data->accel_x_g = ((float)raw_x - s_calibration.x_zero_raw) /
                      s_calibration.x_sensitivity_raw_per_g;
    data->accel_y_g = ((float)raw_y - s_calibration.y_zero_raw) /
                      s_calibration.y_sensitivity_raw_per_g;
    data->accel_z_g = ((float)raw_z - s_calibration.z_zero_raw) /
                      s_calibration.z_sensitivity_raw_per_g;
}

int32_t ADXL335_GToMg(float acceleration_g)
{
    if (acceleration_g >= 0.0f)
    {
        return (int32_t)(acceleration_g * 1000.0f + 0.5f);
    }

    return (int32_t)(acceleration_g * 1000.0f - 0.5f);
}
