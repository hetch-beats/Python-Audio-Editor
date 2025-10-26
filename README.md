# Python Audio Editor

A simple, open-source audio editor built with Python and Tkinter. This application provides a graphical user interface for visualizing waveforms, performing basic audio editing, and applying common audio effects.

-----

## Description

This project is a lightweight Digital Audio Workstation (DAW) proof-of-concept created entirely in Python. It uses `pydub` for high-level audio manipulation, `scipy` for signal processing, and `matplotlib` for an interactive waveform display. It is designed as a straightforward, educational example of how audio processing can be implemented in a desktop application.

-----

## Features

  * **File Handling**: Import and export common audio formats (`.wav`, `.mp3`, `.ogg`).
  * **Interactive Waveform Display**: Visualize the audio waveform with support for zooming and panning.
  * **Region Selection**: Click and drag on the waveform to select a specific portion of the audio for editing.
  * **Core Editing Tools**:
      * Cut
      * Copy
      * Paste
      * Delete
      * Split
  * **Built-in Audio Effects**:
      * 6-Band Equalizer
      * Reverb
      * Flanger

-----

## Getting Started

### Prerequisites

  * Python 3.6 or newer.
  * `pip` (Python package installer).
  * **FFmpeg**: This is required by `pydub` to handle non-WAV files like MP3 and OGG. You must install it and ensure it is available in your system's PATH.

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/your-repository-name.git
    cd your-repository-name
    ```

2.  **(Recommended) Create and activate a virtual environment:**

    ```bash
    # For Windows
    python -m venv venv
    .\venv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required packages:**

    ```bash
    pip install numpy pydub scipy matplotlib
    ```

-----

## Usage

To run the application, execute the main Python script from your terminal:

```bash
python your_script_name.py
```

### How It Works

1.  **Import Audio**: Go to `File > Import Audio` to load a file.
2.  **Make a Selection**: Click and drag on the waveform to highlight a region.
3.  **Edit**: Use the buttons in the **Editing Tools** panel to modify your selection.
4.  **Apply Effects**: Click an effect button to open its control window. Adjust the parameters and click **Apply**. The effect will be applied to your selection or, if none is made, to the entire track.
5.  **Export Audio**: Go to `File > Export Modified Audio` to save your work.

-----

## Dependencies

This project relies on the following Python libraries:

  * **Tkinter** (Standard library)
  * **NumPy**
  * **Pydub**
  * **SciPy**
  * **Matplotlib**

-----

## License

This project is open-source and available under the MIT License. See the `LICENSE` file for more details.