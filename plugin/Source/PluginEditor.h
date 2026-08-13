#pragma once

#include "PluginProcessor.h"

//==============================================================================
class ForestUtilityAudioProcessorEditor : public juce::AudioProcessorEditor
{
public:
    explicit ForestUtilityAudioProcessorEditor (ForestUtilityAudioProcessor&);
    ~ForestUtilityAudioProcessorEditor() override = default;

    void paint (juce::Graphics&) override;
    void resized() override;

private:
    using APVTS = juce::AudioProcessorValueTreeState;

    // A rotary slider with a caption underneath, wired to a parameter.
    struct Knob
    {
        juce::Slider slider;
        juce::Label  label;
        std::unique_ptr<APVTS::SliderAttachment> attachment;
    };

    void addKnob (Knob& k, const juce::String& paramID, const juce::String& text);

    //==========================================================================
    // Stereo peak meters + a phase-correlation bar, polled from the processor.
    struct MeterPanel : juce::Component,
                        private juce::Timer
    {
        explicit MeterPanel (ForestUtilityAudioProcessor& p) : proc (p) { startTimerHz (30); }
        void paint (juce::Graphics&) override;

    private:
        void timerCallback() override;

        ForestUtilityAudioProcessor& proc;
        float dispL = 0.0f, dispR = 0.0f, dispCorr = 0.0f; // decayed display values
    };

    ForestUtilityAudioProcessor& proc;

    Knob inGain, outGain, hp, lp, width, pan, bassFreq, mix;
    MeterPanel meters { proc };

    juce::ToggleButton bassMonoBtn { "Mono Maker" }, monoBtn { "Fold to Mono" },
                       invLBtn { "Invert L" }, invRBtn { "Invert R" };
    std::unique_ptr<APVTS::ButtonAttachment> bassMonoAtt, monoAtt, invLAtt, invRAtt;

    juce::ComboBox modeBox;
    juce::Label    modeLabel;
    std::unique_ptr<APVTS::ComboBoxAttachment> modeAtt;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (ForestUtilityAudioProcessorEditor)
};
