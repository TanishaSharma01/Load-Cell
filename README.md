# Load Cell Data Logger

Arduino-based load cell data logging system for RCS thruster thrust measurements. Reads weight data from HX711 load cell amplifier and logs it to Excel with timestamps.

## Hardware Requirements

- Arduino Uno
- HX711 Load Cell Amplifier
- Load Cell (strain gauge)
- USB cable

## Software Requirements

### Arduino
- Arduino IDE
- HX711_ADC library: https://github.com/olkal/HX711_ADC

### Python
- Python 3.x
- Required packages:
```bash
pip install pyserial pandas openpyxl
```

## Installation

1. **Install HX711 Library in Arduino IDE:**
   - Sketch → Include Library → Manage Libraries
   - Search "HX711_ADC"
   - Install by Olav Kallhovd

2. **Upload Arduino Code:**
   - Open `load_cell_calibration.ino` in Arduino IDE
   - Select board: Tools → Board → Arduino Uno
   - Select port: Tools → Port → (your COM port)
   - Click Upload

3. **Set up Python environment:**
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install pyserial pandas openpyxl
```

## Usage

### First Time Setup - Calibration

1. Connect Arduino and run the Python logger:
```bash
python load_cell_logger.py
```

2. Follow calibration prompts:
   - Type `t` and press Enter to tare (zero the scale)
   - Place a known weight on the load cell
   - Type the weight value (e.g., `100.0`) and press Enter
   - Type `y` to save calibration or `n` to skip

### Normal Operation - Data Logging

1. Run the logger:
```bash
python load_cell_logger.py
```

2. Commands during logging:
   - `t` - Tare (zero) the scale
   - `r` - Recalibrate
   - `c` - Change calibration factor manually
   - `s` - Show current statistics
   - `q` - Quit and save data to Excel

3. Excel files are automatically saved as `thrust_data_YYYYMMDD_HHMMSS.xlsx`

## Output Format

Excel file contains three columns:
- **Timestamp**: Date and time of each reading
- **Time_Seconds**: Elapsed time from start of logging
- **Weight_g**: Weight reading in grams

## Troubleshooting

### "Could not connect to COM port"
- Close Arduino IDE Serial Monitor
- Check correct port in `load_cell_logger.py` (line 8: `ARDUINO_PORT`)
- Windows: `COM3`, `COM5`, etc.
- Mac/Linux: `/dev/ttyUSB0`, `/dev/ttyACM0`, etc.

### "Permission denied" error
- **Windows**: Close Arduino IDE completely
- **Linux**: Add user to dialout group:
  ```bash
  sudo usermod -a -G dialout $USER
  ```
  Then log out and back in

### Reading "nan" values
- Load cell is not connected or wired incorrectly
- Check wiring connections
- Verify HX711 has power (LED should be on)

### Getting negative weights
- Uncomment `LoadCell.setReverseOutput();` in Arduino code (line 46)

### Excel shows "########" in cells
- Columns are too narrow
- Double-click column dividers to auto-resize
- Or select all columns → Right-click → AutoFit Column Width

## Configuration

Edit `load_cell_logger.py`:
```python
ARDUINO_PORT = 'COM5'  # Change to your port
BAUD_RATE = 57600      # Must match Arduino (don't change)
```

## Project Structure

```
load-cell/
├── load_cell_calibration.ino    # Arduino sketch
├── load_cell_logger.py          # Python data logger
├── README.md                    # This file
├── requirements.txt             # Python dependencies
└── thrust_data_*.xlsx           # Generated data files
```

## Quick Start Guide

1. Wire HX711 to Arduino (pins 4, 5)
2. Upload Arduino code
3. Install Python packages: `pip install pyserial pandas openpyxl`
4. Edit COM port in `load_cell_logger.py`
5. Run: `python load_cell_logger.py`
6. Calibrate with known weight
7. Log data during thruster tests
8. Type `q` to save Excel file

## Features

- Real-time weight data logging
- Automatic timestamping
- Interactive calibration process
- Live statistics display
- Auto-formatted Excel output
- Thread-safe data collection
- Calibration value storage in EEPROM

## Notes

- Always tare (zero) the scale before each test
- Keep known calibration weights handy
- Load cell sensitivity depends on proper mounting
- Avoid vibrations during calibration
- Regular recalibration recommended for accuracy

## Team

ANU Rocketry Propulsion Team - RCS Thruster Project
