cmake_minimum_required(VERSION 3.22)

project(ForestUtility VERSION 1.0.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ---------------------------------------------------------------------------
# JUCE
# ---------------------------------------------------------------------------
# Pulls JUCE at configure time. Set JUCE_DIR to a local checkout to build
# offline (e.g. -DJUCE_DIR=/path/to/JUCE).
option(JUCE_DIR "Path to a local JUCE checkout (skips the network fetch)" "")

if(JUCE_DIR)
    add_subdirectory(${JUCE_DIR} ${CMAKE_BINARY_DIR}/JUCE)
else()
    include(FetchContent)
    FetchContent_Declare(
        JUCE
        GIT_REPOSITORY https://github.com/juce-framework/JUCE.git
        GIT_TAG        8.0.8
        GIT_SHALLOW    TRUE)
    FetchContent_MakeAvailable(JUCE)
endif()

# ---------------------------------------------------------------------------
# The plugin
# ---------------------------------------------------------------------------
juce_add_plugin(ForestUtility
    COMPANY_NAME          "DustinPainterSound"
    BUNDLE_ID             "com.dustinpaintersound.forestutility"
    PLUGIN_MANUFACTURER_CODE Dpsd
    PLUGIN_CODE              Futl
    FORMATS                  AU VST3 Standalone
    PRODUCT_NAME             "Forest Utility"
    IS_SYNTH                 FALSE
    NEEDS_MIDI_INPUT         FALSE
    NEEDS_MIDI_OUTPUT        FALSE
    IS_MIDI_EFFECT           FALSE
    COPY_PLUGIN_AFTER_BUILD  FALSE
    VST3_CATEGORIES          "Fx" "Tools"
    AU_MAIN_TYPE             "kAudioUnitType_Effect")

target_sources(ForestUtility PRIVATE
    Source/PluginProcessor.cpp
    Source/PluginEditor.cpp)

target_compile_definitions(ForestUtility PUBLIC
    JUCE_WEB_BROWSER=0
    JUCE_USE_CURL=0
    JUCE_VST3_CAN_REPLACE_VST2=0
    JUCE_DISPLAY_SPLASH_SCREEN=0)

target_link_libraries(ForestUtility PRIVATE
    juce::juce_audio_utils
    juce::juce_dsp
    PUBLIC
    juce::juce_recommended_config_flags
    juce::juce_recommended_lto_flags
    juce::juce_recommended_warning_flags)
