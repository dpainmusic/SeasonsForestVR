#include "PluginProcessor.h"
#include "PluginEditor.h"

//==============================================================================
namespace pid
{
    static constexpr auto inGain    = "inGain";
    static constexpr auto outGain   = "outGain";
    static constexpr auto hpFreq    = "hpFreq";
    static constexpr auto lpFreq    = "lpFreq";
    static constexpr auto width     = "width";
    static constexpr auto pan       = "pan";
    static constexpr auto invL      = "invL";
    static constexpr auto invR      = "invR";
    static constexpr auto bassMono  = "bassMono";
    static constexpr auto bassFreq  = "bassFreq";
    static constexpr auto mono      = "mono";
    static constexpr auto mode      = "mode";
    static constexpr auto mix       = "mix";
}

//==============================================================================
ForestUtilityAudioProcessor::ForestUtilityAudioProcessor()
    : AudioProcessor (BusesProperties()
          .withInput  ("Input",  juce::AudioChannelSet::stereo(), true)
          .withOutput ("Output", juce::AudioChannelSet::stereo(), true)),
      apvts (*this, nullptr, "state", createLayout())
{
}

juce::AudioProcessorValueTreeState::ParameterLayout
ForestUtilityAudioProcessor::createLayout()
{
    using P   = juce::AudioParameterFloat;
    using B   = juce::AudioParameterBool;
    using C   = juce::AudioParameterChoice;
    using Att = juce::AudioParameterFloatAttributes;

    auto dB = [] (float v) { return juce::String (v, 1) + " dB"; };

    juce::AudioProcessorValueTreeState::ParameterLayout layout;

    layout.add (std::make_unique<P> (juce::ParameterID { pid::inGain, 1 }, "Input Gain",
        juce::NormalisableRange<float> (-60.0f, 24.0f, 0.01f), 0.0f,
        Att().withStringFromValueFunction ([dB] (float v, int) { return dB (v); })));

    layout.add (std::make_unique<P> (juce::ParameterID { pid::outGain, 1 }, "Output Gain",
        juce::NormalisableRange<float> (-60.0f, 24.0f, 0.01f), 0.0f,
        Att().withStringFromValueFunction ([dB] (float v, int) { return dB (v); })));

    // Log-ish frequency ranges for the filters.
    juce::NormalisableRange<float> hpRange (20.0f, 2000.0f, 0.0f, 0.3f);
    layout.add (std::make_unique<P> (juce::ParameterID { pid::hpFreq, 1 }, "High-Pass",
        hpRange, 20.0f,
        Att().withStringFromValueFunction ([] (float v, int)
            { return v <= 20.5f ? juce::String ("Off")
                                 : juce::String (juce::roundToInt (v)) + " Hz"; })));

    juce::NormalisableRange<float> lpRange (500.0f, 20000.0f, 0.0f, 0.3f);
    layout.add (std::make_unique<P> (juce::ParameterID { pid::lpFreq, 1 }, "Low-Pass",
        lpRange, 20000.0f,
        Att().withStringFromValueFunction ([] (float v, int)
            { return v >= 19900.0f ? juce::String ("Off")
                                   : juce::String (juce::roundToInt (v)) + " Hz"; })));

    layout.add (std::make_unique<P> (juce::ParameterID { pid::width, 1 }, "Width",
        juce::NormalisableRange<float> (0.0f, 200.0f, 0.1f), 100.0f,
        Att().withStringFromValueFunction ([] (float v, int)
            { return juce::String (juce::roundToInt (v)) + " %"; })));

    layout.add (std::make_unique<P> (juce::ParameterID { pid::pan, 1 }, "Pan",
        juce::NormalisableRange<float> (-100.0f, 100.0f, 0.1f), 0.0f,
        Att().withStringFromValueFunction ([] (float v, int)
        {
            const int a = juce::roundToInt (std::abs (v));
            if (a == 0) return juce::String ("C");
            return juce::String (a) + (v < 0.0f ? " L" : " R");
        })));

    layout.add (std::make_unique<B> (juce::ParameterID { pid::invL, 1 }, "Invert L", false));
    layout.add (std::make_unique<B> (juce::ParameterID { pid::invR, 1 }, "Invert R", false));

    layout.add (std::make_unique<B> (juce::ParameterID { pid::bassMono, 1 }, "Mono Maker", false));

    juce::NormalisableRange<float> bassRange (20.0f, 500.0f, 0.0f, 0.5f);
    layout.add (std::make_unique<P> (juce::ParameterID { pid::bassFreq, 1 }, "Mono Below",
        bassRange, 120.0f,
        Att().withStringFromValueFunction ([] (float v, int)
            { return juce::String (juce::roundToInt (v)) + " Hz"; })));

    layout.add (std::make_unique<B> (juce::ParameterID { pid::mono, 1 }, "Fold to Mono", false));

    layout.add (std::make_unique<C> (juce::ParameterID { pid::mode, 1 }, "Mode",
        juce::StringArray { "Stereo", "Mid", "Side", "Left", "Right", "Swap L/R" }, 0));

    layout.add (std::make_unique<P> (juce::ParameterID { pid::mix, 1 }, "Mix",
        juce::NormalisableRange<float> (0.0f, 100.0f, 0.1f), 100.0f,
        Att().withStringFromValueFunction ([] (float v, int)
            { return juce::String (juce::roundToInt (v)) + " %"; })));

    return layout;
}

//==============================================================================
void ForestUtilityAudioProcessor::prepareToPlay (double sampleRate, int samplesPerBlock)
{
    sr = sampleRate;
    for (auto* f : { &hpL, &hpR, &lpL, &lpR, &sideHP }) f->reset();

    const double ramp = 0.02; // 20 ms
    inGainSm .reset (sampleRate, ramp);
    outGainSm.reset (sampleRate, ramp);
    widthSm  .reset (sampleRate, ramp);
    panSm    .reset (sampleRate, ramp);
    mixSm    .reset (sampleRate, ramp);
    meterL.store (0.0f); meterR.store (0.0f); meterCorr.store (0.0f);
    juce::ignoreUnused (samplesPerBlock);
}

bool ForestUtilityAudioProcessor::isBusesLayoutSupported (const BusesLayout& layouts) const
{
    const auto& in  = layouts.getMainInputChannelSet();
    const auto& out = layouts.getMainOutputChannelSet();
    if (in != out) return false;
    return in == juce::AudioChannelSet::mono()
        || in == juce::AudioChannelSet::stereo();
}

//==============================================================================
void ForestUtilityAudioProcessor::processBlock (juce::AudioBuffer<float>& buffer,
                                                juce::MidiBuffer&)
{
    juce::ScopedNoDenormals noDenormals;

    const int numCh   = buffer.getNumChannels();
    const int numSamp = buffer.getNumSamples();

    // ---- read parameters ----------------------------------------------------
    const float inDb    = apvts.getRawParameterValue (pid::inGain)->load();
    const float outDb   = apvts.getRawParameterValue (pid::outGain)->load();
    const float hpHz    = apvts.getRawParameterValue (pid::hpFreq)->load();
    const float lpHz    = apvts.getRawParameterValue (pid::lpFreq)->load();
    const float widthPc = apvts.getRawParameterValue (pid::width)->load();
    const float panPc   = apvts.getRawParameterValue (pid::pan)->load();
    const bool  invLeft = apvts.getRawParameterValue (pid::invL)->load() > 0.5f;
    const bool  invRight= apvts.getRawParameterValue (pid::invR)->load() > 0.5f;
    const bool  bassOn  = apvts.getRawParameterValue (pid::bassMono)->load() > 0.5f;
    const float bassHz  = apvts.getRawParameterValue (pid::bassFreq)->load();
    const bool  foldMono= apvts.getRawParameterValue (pid::mono)->load() > 0.5f;
    const auto  chMode  = (ChannelMode) (int) apvts.getRawParameterValue (pid::mode)->load();

    inGainSm .setTargetValue (juce::Decibels::decibelsToGain (inDb));
    outGainSm.setTargetValue (juce::Decibels::decibelsToGain (outDb));
    widthSm  .setTargetValue (widthPc * 0.01f);
    panSm    .setTargetValue (panPc  * 0.01f); // -1 = hard left, +1 = hard right
    mixSm    .setTargetValue (apvts.getRawParameterValue (pid::mix)->load() * 0.01f);

    const float polL = invLeft  ? -1.0f : 1.0f;
    const float polR = invRight ? -1.0f : 1.0f;

    const bool hpActive = hpHz > 20.5f;
    const bool lpActive = lpHz < 19900.0f;
    if (hpActive) { hpL.setCutoff (hpHz, sr); hpR.setCutoff (hpHz, sr); }
    if (lpActive) { lpL.setCutoff (lpHz, sr); lpR.setCutoff (lpHz, sr); }
    if (bassOn)   { sideHP.setCutoff (bassHz, sr); }

    auto* L = buffer.getWritePointer (0);
    auto* R = numCh > 1 ? buffer.getWritePointer (1) : nullptr;

    // Metering accumulators for this block.
    float peakL = 0.0f, peakR = 0.0f;
    float sumLR = 0.0f, sumLL = 0.0f, sumRR = 0.0f;

    for (int n = 0; n < numSamp; ++n)
    {
        // Dry signal for the wet/dry blend = the untouched input.
        const float dryL = L[n];
        const float dryR = (R != nullptr ? R[n] : L[n]);

        const float g = inGainSm.getNextValue();
        float l = L[n] * g * polL;
        float r = (R != nullptr ? R[n] : L[n]) * g * polR;

        // ---- filters (per channel) -----------------------------------------
        if (hpActive) { l = hpL.process (l).hp; r = hpR.process (r).hp; }
        if (lpActive) { l = lpL.process (l).lp; r = lpR.process (r).lp; }

        // ---- M/S domain -----------------------------------------------------
        float mid  = 0.5f * (l + r);
        float side = 0.5f * (l - r);

        // Mono maker: high-pass the side so low frequencies collapse to mono.
        if (bassOn)
            side = sideHP.process (side).hp;

        // Stereo width around the mid.
        side *= widthSm.getNextValue();

        if (foldMono)
            side = 0.0f;

        // Decode.
        float outL = mid + side;
        float outR = mid - side;

        // ---- channel / monitor mode ----------------------------------------
        switch (chMode)
        {
            case MidOnly:   outL = outR = mid;          break;
            case SideOnly:  outL = side; outR = -side;  break;
            case LeftOnly:  outR = outL;                break;
            case RightOnly: outL = outR;                break;
            case Swap:      std::swap (outL, outR);     break;
            case Stereo:    default:                    break;
        }

        // ---- pan / balance: linear taper, attenuate the opposite side ------
        const float pan = panSm.getNextValue();
        if (pan > 0.0f)      outL *= (1.0f - pan);   // pan right -> lower left
        else if (pan < 0.0f) outR *= (1.0f + pan);   // pan left  -> lower right

        const float og = outGainSm.getNextValue();
        float wetL = outL * og;
        float wetR = outR * og;

        // ---- wet / dry blend -----------------------------------------------
        const float m = mixSm.getNextValue();
        const float finalL = wetL * m + dryL * (1.0f - m);
        const float finalR = wetR * m + dryR * (1.0f - m);

        L[n] = finalL;
        if (R != nullptr) R[n] = finalR;

        // ---- metering ------------------------------------------------------
        peakL = juce::jmax (peakL, std::abs (finalL));
        peakR = juce::jmax (peakR, std::abs (finalR));
        sumLR += finalL * finalR;
        sumLL += finalL * finalL;
        sumRR += finalR * finalR;
    }

    // Publish meters for the editor. Correlation is the normalised
    // cross-correlation of L and R over the block: +1 mono/in-phase,
    // 0 uncorrelated (wide), -1 anti-phase (mono-cancelling).
    meterL.store (peakL, std::memory_order_relaxed);
    meterR.store (peakR, std::memory_order_relaxed);
    const float denom = std::sqrt (sumLL * sumRR);
    meterCorr.store (denom > 1.0e-9f ? juce::jlimit (-1.0f, 1.0f, sumLR / denom) : 0.0f,
                     std::memory_order_relaxed);
}

//==============================================================================
juce::AudioProcessorEditor* ForestUtilityAudioProcessor::createEditor()
{
    return new ForestUtilityAudioProcessorEditor (*this);
}

void ForestUtilityAudioProcessor::getStateInformation (juce::MemoryBlock& destData)
{
    if (auto xml = apvts.copyState().createXml())
        copyXmlToBinary (*xml, destData);
}

void ForestUtilityAudioProcessor::setStateInformation (const void* data, int sizeInBytes)
{
    if (auto xml = getXmlFromBinary (data, sizeInBytes))
        if (xml->hasTagName (apvts.state.getType()))
            apvts.replaceState (juce::ValueTree::fromXml (*xml));
}

//==============================================================================
juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter()
{
    return new ForestUtilityAudioProcessor();
}
