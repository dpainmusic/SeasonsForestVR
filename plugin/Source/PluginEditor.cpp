#include "PluginEditor.h"

//==============================================================================
namespace colours
{
    static const juce::Colour bg      { 0xff1d241f }; // deep forest
    static const juce::Colour panel   { 0xff2a352b };
    static const juce::Colour accent   { 0xff7fc98a }; // moss green
    static const juce::Colour text    { 0xffe6efe6 };
    static const juce::Colour dim      { 0xff9fb0a1 };
}

//==============================================================================
ForestUtilityAudioProcessorEditor::ForestUtilityAudioProcessorEditor (
        ForestUtilityAudioProcessor& p)
    : AudioProcessorEditor (&p), proc (p)
{
    addKnob (inGain,   "inGain",   "Input");
    addKnob (hp,       "hpFreq",   "High-Pass");
    addKnob (lp,       "lpFreq",   "Low-Pass");
    addKnob (width,    "width",    "Width");
    addKnob (pan,      "pan",      "Pan");
    addKnob (bassFreq, "bassFreq", "Mono Below");
    addKnob (mix,      "mix",      "Mix");
    addKnob (outGain,  "outGain",  "Output");

    addAndMakeVisible (meters);

    auto styleToggle = [this] (juce::ToggleButton& b)
    {
        b.setColour (juce::ToggleButton::textColourId,   colours::text);
        b.setColour (juce::ToggleButton::tickColourId,   colours::accent);
        b.setColour (juce::ToggleButton::tickDisabledColourId, colours::dim);
        addAndMakeVisible (b);
    };
    styleToggle (bassMonoBtn);
    styleToggle (monoBtn);
    styleToggle (invLBtn);
    styleToggle (invRBtn);
    bassMonoAtt = std::make_unique<APVTS::ButtonAttachment> (proc.apvts, "bassMono", bassMonoBtn);
    monoAtt     = std::make_unique<APVTS::ButtonAttachment> (proc.apvts, "mono",     monoBtn);
    invLAtt     = std::make_unique<APVTS::ButtonAttachment> (proc.apvts, "invL",     invLBtn);
    invRAtt     = std::make_unique<APVTS::ButtonAttachment> (proc.apvts, "invR",     invRBtn);

    modeBox.addItemList ({ "Stereo", "Mid", "Side", "Left", "Right", "Swap L/R" }, 1);
    modeBox.setColour (juce::ComboBox::backgroundColourId, colours::panel);
    modeBox.setColour (juce::ComboBox::textColourId,       colours::text);
    modeBox.setColour (juce::ComboBox::outlineColourId,    colours::accent.withAlpha (0.4f));
    addAndMakeVisible (modeBox);
    modeAtt = std::make_unique<APVTS::ComboBoxAttachment> (proc.apvts, "mode", modeBox);

    modeLabel.setText ("Mode", juce::dontSendNotification);
    modeLabel.setJustificationType (juce::Justification::centred);
    modeLabel.setColour (juce::Label::textColourId, colours::dim);
    addAndMakeVisible (modeLabel);

    setSize (800, 420);
    setResizable (true, true);
    setResizeLimits (660, 380, 1200, 640);
}

void ForestUtilityAudioProcessorEditor::addKnob (Knob& k, const juce::String& paramID,
                                                 const juce::String& text)
{
    k.slider.setSliderStyle (juce::Slider::RotaryHorizontalVerticalDrag);
    k.slider.setTextBoxStyle (juce::Slider::TextBoxBelow, false, 76, 18);
    k.slider.setColour (juce::Slider::rotarySliderFillColourId,   colours::accent);
    k.slider.setColour (juce::Slider::rotarySliderOutlineColourId, colours::panel);
    k.slider.setColour (juce::Slider::thumbColourId,              colours::text);
    k.slider.setColour (juce::Slider::textBoxTextColourId,        colours::text);
    k.slider.setColour (juce::Slider::textBoxOutlineColourId,     juce::Colours::transparentBlack);
    addAndMakeVisible (k.slider);

    k.label.setText (text, juce::dontSendNotification);
    k.label.setJustificationType (juce::Justification::centred);
    k.label.setColour (juce::Label::textColourId, colours::dim);
    addAndMakeVisible (k.label);

    k.attachment = std::make_unique<APVTS::SliderAttachment> (proc.apvts, paramID, k.slider);
}

//==============================================================================
void ForestUtilityAudioProcessorEditor::paint (juce::Graphics& g)
{
    g.fillAll (colours::bg);

    auto header = getLocalBounds().removeFromTop (44).toFloat();
    g.setColour (colours::panel);
    g.fillRect (header);
    g.setColour (colours::accent);
    g.setFont (juce::Font (juce::FontOptions (20.0f, juce::Font::bold)));
    g.drawText ("FOREST UTILITY", header.reduced (16, 0),
                juce::Justification::centredLeft);
    g.setColour (colours::dim);
    g.setFont (juce::Font (juce::FontOptions (12.0f)));
    g.drawText ("gain  \xc2\xb7  width  \xc2\xb7  mono maker  \xc2\xb7  M/S",
                header.reduced (16, 0), juce::Justification::centredRight);
}

void ForestUtilityAudioProcessorEditor::resized()
{
    auto area = getLocalBounds();
    area.removeFromTop (44);          // header
    area.reduce (12, 12);

    // --- top row: eight knobs -----------------------------------------------
    auto knobRow = area.removeFromTop (juce::jmax (150, area.getHeight() - 158));
    Knob* knobs[] = { &inGain, &hp, &lp, &width, &pan, &bassFreq, &mix, &outGain };
    const int n  = (int) std::size (knobs);
    const int cw = knobRow.getWidth() / n;

    for (int i = 0; i < n; ++i)
    {
        auto cell = knobRow.removeFromLeft (i == n - 1 ? knobRow.getWidth() : cw);
        knobs[i]->label.setBounds (cell.removeFromBottom (18));
        knobs[i]->slider.setBounds (cell.reduced (4));
    }

    area.removeFromTop (8);

    // --- metering strip -----------------------------------------------------
    meters.setBounds (area.removeFromTop (64));
    area.removeFromTop (8);

    // --- bottom: 2x2 toggle grid on the left, Mode on the right -------------
    auto bottom  = area;
    auto modeCell = bottom.removeFromRight (juce::jmax (180, bottom.getWidth() / 4));
    modeLabel.setBounds (modeCell.removeFromTop (16));
    modeBox.setBounds (modeCell.withSizeKeepingCentre (juce::jmin (180, modeCell.getWidth()), 26));

    auto rowTop = bottom.removeFromTop (bottom.getHeight() / 2);
    auto rowBot = bottom;
    const int hw = rowTop.getWidth() / 2;
    bassMonoBtn.setBounds (rowTop.removeFromLeft (hw).withSizeKeepingCentre (140, 22));
    invLBtn    .setBounds (rowTop.withSizeKeepingCentre (140, 22));
    monoBtn    .setBounds (rowBot.removeFromLeft (hw).withSizeKeepingCentre (140, 22));
    invRBtn    .setBounds (rowBot.withSizeKeepingCentre (140, 22));
}

//==============================================================================
void ForestUtilityAudioProcessorEditor::MeterPanel::timerCallback()
{
    // Fast attack, slow release for the level meters; smooth both ways for
    // the correlation needle.
    auto ballistic = [] (float disp, float target)
    {
        return target > disp ? target : disp * 0.80f + target * 0.20f;
    };
    dispL    = ballistic (dispL, proc.getMeterLeftPeak());
    dispR    = ballistic (dispR, proc.getMeterRightPeak());
    dispCorr = dispCorr * 0.78f + proc.getCorrelation() * 0.22f;
    repaint();
}

void ForestUtilityAudioProcessorEditor::MeterPanel::paint (juce::Graphics& g)
{
    auto area = getLocalBounds().toFloat();
    g.setColour (colours::panel);
    g.fillRoundedRectangle (area, 4.0f);
    area.reduce (8.0f, 6.0f);

    const float labelW = 22.0f;
    const float rowH   = 15.0f;
    const float gap    = 3.0f;

    // Colour a level bar by its peak dB.
    auto levelColour = [] (float dB)
    {
        if (dB > -3.0f)  return juce::Colour (0xffe0685a); // red — near clipping
        if (dB > -12.0f) return juce::Colour (0xffe6c65a); // amber
        return colours::accent;                            // green — healthy
    };

    // --- draw one horizontal peak bar ---------------------------------------
    auto drawLevel = [&] (juce::Rectangle<float> r, const juce::String& tag, float peak)
    {
        auto lab = r.removeFromLeft (labelW);
        g.setColour (colours::dim);
        g.setFont (juce::Font (juce::FontOptions (11.0f)));
        g.drawText (tag, lab, juce::Justification::centredLeft);

        g.setColour (colours::bg);
        g.fillRoundedRectangle (r, 2.0f);

        const float dB   = juce::Decibels::gainToDecibels (peak, -60.0f);
        const float frac = juce::jlimit (0.0f, 1.0f, (dB + 60.0f) / 60.0f);
        if (frac > 0.001f)
        {
            g.setColour (levelColour (dB));
            g.fillRoundedRectangle (r.withWidth (r.getWidth() * frac), 2.0f);
        }
        // -12 dB and -3 dB tick marks.
        g.setColour (colours::dim.withAlpha (0.35f));
        for (float mark : { -12.0f, -3.0f })
        {
            const float x = r.getX() + r.getWidth() * (mark + 60.0f) / 60.0f;
            g.drawVerticalLine ((int) x, r.getY(), r.getBottom());
        }
    };

    auto body = area;
    drawLevel (body.removeFromTop (rowH), "L", dispL);
    body.removeFromTop (gap);
    drawLevel (body.removeFromTop (rowH), "R", dispR);
    body.removeFromTop (gap + 2.0f);

    // --- correlation meter: -1 (anti-phase) … 0 … +1 (mono) -----------------
    auto corr = body;
    auto clab = corr.removeFromLeft (labelW);
    g.setColour (colours::dim);
    g.setFont (juce::Font (juce::FontOptions (11.0f)));
    g.drawText ("\xe2\x8c\x80", clab, juce::Justification::centredLeft); // ⌀

    g.setColour (colours::bg);
    g.fillRoundedRectangle (corr, 2.0f);

    const float cx  = corr.getCentreX();
    const float val = juce::jlimit (-1.0f, 1.0f, dispCorr);
    const float end = cx + val * (corr.getWidth() * 0.5f);
    juce::Rectangle<float> fill (juce::jmin (cx, end), corr.getY(),
                                 std::abs (end - cx), corr.getHeight());
    g.setColour (val >= 0.0f ? colours::accent : juce::Colour (0xffe0685a));
    g.fillRect (fill);

    g.setColour (colours::text.withAlpha (0.6f));
    g.drawVerticalLine ((int) cx, corr.getY(), corr.getBottom()); // centre (0)
    g.setColour (colours::dim);
    g.setFont (juce::Font (juce::FontOptions (9.0f)));
    g.drawText ("-1", corr.removeFromLeft (14), juce::Justification::centredLeft);
    g.drawText ("+1", corr.removeFromRight (14), juce::Justification::centredRight);
}
