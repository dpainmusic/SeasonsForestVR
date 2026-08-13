#pragma once

#include <juce_audio_processors/juce_audio_processors.h>
#include <juce_dsp/juce_dsp.h>

//==============================================================================
/**
    A topology-preserving-transform state-variable filter (Zavalishin / Cytomic).
    Processes one sample at a time and exposes low-pass, high-pass and band-pass
    outputs simultaneously from a single set of state. Cheap, stable when the
    cutoff is modulated, and identical between platforms — which is what we want
    for a utility plugin that has to null-test against itself.
*/
struct TPTSVF
{
    void reset() noexcept { s1 = s2 = 0.0f; }

    // Q = 1/sqrt(2) gives a 2nd-order Butterworth response.
    void setCutoff (float freqHz, double sampleRate, float q = 0.70710678f) noexcept
    {
        const float wc = std::tan (juce::MathConstants<float>::pi
                                   * juce::jlimit (1.0f, (float) (sampleRate * 0.49),
                                                   freqHz) / (float) sampleRate);
        const float k = 1.0f / q;
        a1 = 1.0f / (1.0f + wc * (wc + k));
        a2 = wc * a1;
        a3 = wc * a2;
    }

    // Returns { lowpass, highpass } for one input sample.
    struct Out { float lp, hp; };
    inline Out process (float x) noexcept
    {
        const float v3 = x - s2;
        const float v1 = a1 * s1 + a2 * v3;
        const float v2 = s2 + a2 * s1 + a3 * v3;
        s1 = 2.0f * v1 - s1;
        s2 = 2.0f * v2 - s2;
        return { v2, x - (1.0f / 0.70710678f) * v1 - v2 };
    }

private:
    float a1 = 0.0f, a2 = 0.0f, a3 = 0.0f;
    float s1 = 0.0f, s2 = 0.0f;
};

//==============================================================================
class ForestUtilityAudioProcessor : public juce::AudioProcessor
{
public:
    ForestUtilityAudioProcessor();
    ~ForestUtilityAudioProcessor() override = default;

    //==========================================================================
    void prepareToPlay (double sampleRate, int samplesPerBlock) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported (const BusesLayout& layouts) const override;
    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;

    //==========================================================================
    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override { return true; }

    const juce::String getName() const override { return JucePlugin_Name; }
    bool acceptsMidi() const override { return false; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    double getTailLengthSeconds() const override { return 0.0; }

    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram (int) override {}
    const juce::String getProgramName (int) override { return {}; }
    void changeProgramName (int, const juce::String&) override {}

    void getStateInformation (juce::MemoryBlock& destData) override;
    void setStateInformation (const void* data, int sizeInBytes) override;

    //==========================================================================
    juce::AudioProcessorValueTreeState apvts;

    // Channel/monitor modes, kept in sync with the "mode" choice parameter.
    enum ChannelMode { Stereo = 0, MidOnly, SideOnly, LeftOnly, RightOnly, Swap };

    // Metering — written on the audio thread, read by the editor's timer.
    // Peak levels are linear (0..1+); correlation is -1 (out of phase) … +1.
    float getMeterLeftPeak()  const noexcept { return meterL.load (std::memory_order_relaxed); }
    float getMeterRightPeak() const noexcept { return meterR.load (std::memory_order_relaxed); }
    float getCorrelation()    const noexcept { return meterCorr.load (std::memory_order_relaxed); }

private:
    juce::AudioProcessorValueTreeState::ParameterLayout createLayout();

    // Filters (per channel for the main HP/LP, mono for the bass-mono side HP).
    TPTSVF hpL, hpR, lpL, lpR, sideHP;

    // Smoothed continuous parameters to avoid zipper noise.
    juce::SmoothedValue<float> inGainSm, outGainSm, widthSm, panSm, mixSm;

    std::atomic<float> meterL { 0.0f }, meterR { 0.0f }, meterCorr { 0.0f };

    double sr = 44100.0;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ForestUtilityAudioProcessor)
};
