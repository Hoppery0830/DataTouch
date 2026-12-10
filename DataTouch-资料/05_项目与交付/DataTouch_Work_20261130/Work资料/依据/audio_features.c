#include "audio_features.h"
#include "mfcc_tables.h"
#include "analysis_window.h"
#include <math.h>
#include <string.h>

enum { FFT_MAX = 2048, COEFFS = 13, MEL = 26, HIST = 16, MAX_FRAMES = 156 };
static float real[FFT_MAX], imag[FFT_MAX], history[MAX_FRAMES][COEFFS];
static uint16_t previous[1024];
static unsigned frames, sf_count, previous_index;
static float sf_sum;

/* In-place radix-2 FFT. Both transforms share scratch storage and run only
 * in RemoteTask, outside the sample interrupt and motor control task. */
static void transform(unsigned n)
{
    memset(imag, 0, n * sizeof(*imag));
    for (unsigned i = 1, j = 0; i < n; ++i) {
        unsigned bit = n >> 1;
        while (j & bit) { j ^= bit; bit >>= 1; }
        j ^= bit;
        if (i < j) { float tmp = real[i]; real[i] = real[j]; real[j] = tmp; }
    }
    for (unsigned len = 2; len <= n; len *= 2) {
        float angle = -6.283185307179586f / len;
        for (unsigned j = 0; j < len/2; ++j) {
            float wr = cosf(angle*j), wi = sinf(angle*j);
            for (unsigned a = j; a < n; a += len) {
                unsigned b = a + len/2;
                float r = wr*real[b] - wi*imag[b], v = wi*real[b] + wr*imag[b];
                real[b] = real[a]-r; imag[b] = imag[a]-v;
                real[a] += r; imag[a] += v;
            }
        }
    }
}

static void mfcc(const uint16_t *raw)
{
    float peak = 0;
    for (unsigned i = 0; i < 512; ++i) {
        real[i] = (int)raw[i] - 32768;
        peak = fmaxf(peak, fabsf(real[i]));
    }
    if (peak < 8 || frames == MAX_FRAMES) return;
    for (unsigned i = 0; i < 512; ++i) real[i] *= mfcc_windowCoefs[i]/peak;
    transform(512);
    for (unsigned i = 0; i <= 256; ++i)
        real[i] = sqrtf(real[i]*real[i] + imag[i]*imag[i]);
    float mel[MEL];
    unsigned weight = 0;
    for (unsigned m = 0; m < MEL; ++m) {
        float sum = 0;
        for (unsigned i = 0; i < mfcc_filterLengths[m]; ++i)
            sum += real[mfcc_filterPos[m]+i] * mfcc_filterCoefs[weight++];
        mel[m] = logf(sum + 1e-6f);
    }
    for (unsigned c = 0; c < COEFFS; ++c) {
        float sum = 0;
        for (unsigned m = 0; m < MEL; ++m) sum += mel[m]*mfcc_dctCoefs[c*MEL+m];
        history[frames][c] = sum;
    }
    ++frames;
}

void AudioFeatures_Reset(void)
{
    frames = sf_count = 0;
    sf_sum = 0;
    previous_index = UINT32_MAX;
}

void AudioFeatures_Block(unsigned index, const uint16_t raw[1024])
{
    mfcc(raw);
    mfcc(raw+512);
    if (!(index & 1u)) {
        memcpy(previous, raw, sizeof(previous));
        previous_index = index;
        return;
    }
    if (previous_index != index-1) return;
    int32_t sum = 0;
    for (unsigned i = 0; i < FFT_MAX; ++i) {
        int code = (int)(i < 1024 ? previous[i] : raw[i-1024]) - 32768;
        real[i] = code;
        sum += code;
    }
    float mean = roundf((float)sum / FFT_MAX);
    for (unsigned i = 0; i < FFT_MAX; ++i) {
        float q = (real[i]-mean)*s_hann_q15[i]/32768.0f;
        real[i] = fminf(32767.999f, fmaxf(-32768.0f,q));
    }
    transform(FFT_MAX);
    float power_sum = 0, log_sum = 0;
    for (unsigned k = 1; k <= 896; ++k) {
        float power = real[k]*real[k]+imag[k]*imag[k];
        power_sum += power;
        log_sum += logf(fmaxf(power,1e-6f));
    }
    if (power_sum > 0) sf_sum += fminf(1,expf(log_sum/896)/(power_sum/896));
    ++sf_count;
}

static void store_float(uint8_t *out, unsigned index, float value)
{
    memcpy(out + 4 + 4*index, &value, sizeof(value));
}

void AudioFeatures_Result(float rms_mv, unsigned peak_code, uint8_t out[AUDIO_FEATURE_BYTES])
{
    out[0] = (uint8_t)frames; out[1] = 0;
    out[2] = (uint8_t)sf_count; out[3] = 0;
    store_float(out,0,rms_mv > 0.1f ? peak_code * 0.15625f / rms_mv : 0);
    store_float(out,1,sf_count && rms_mv > 0.1f ? sf_sum/sf_count : 0);
    for (unsigned c = 0; c < COEFFS; ++c) {
        float mean = 0, variance = 0, entropy = 0, lo = INFINITY, hi = -INFINITY;
        unsigned bins[HIST] = {0};
        for (unsigned f = 0; f < frames; ++f) {
            float x = history[f][c];
            mean += x;
            lo = fminf(lo,x); hi = fmaxf(hi,x);
        }
        if (frames) mean /= frames;
        for (unsigned f = 0; f < frames; ++f) {
            float x = history[f][c], delta = x - mean;
            variance += delta*delta;
            if (hi-lo >= 1e-6f) {
                unsigned b = (unsigned)((x-lo)/(hi-lo)*HIST);
                ++bins[b < HIST ? b : HIST-1];
            }
        }
        for (unsigned b = 0; b < HIST; ++b) if (bins[b]) {
            float p = (float)bins[b]/frames;
            entropy -= p*log2f(p);
        }
        store_float(out,2+c,mean);
        store_float(out,15+c,frames ? sqrtf(variance/frames) : 0);
        store_float(out,28+c,entropy);
    }
}
