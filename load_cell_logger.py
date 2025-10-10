import serial
import pandas as pd
from datetime import datetime
import time
import threading

# Configuration
ARDUINO_PORT = 'COM5'
BAUD_RATE = 57600


class LoadCellLogger:
    def __init__(self, port, baud_rate):
        self.arduino = serial.Serial(port, baud_rate, timeout=1)
        time.sleep(2)
        self.data = []
        self.running = False
        self.calibration_mode = False
        print(f"Connected to Arduino on {port}")
        print("Waiting for load cell to stabilize...")
        time.sleep(3)

    def read_data(self):
        """Read one line from Arduino"""
        if self.arduino.in_waiting > 0:
            try:
                line = self.arduino.readline().decode('utf-8').strip()
                return line
            except:
                return None
        return None

    def parse_weight(self, line):
        """Extract weight value from Arduino output"""
        if "Load_cell output val:" in line:
            try:
                weight = float(line.split(":")[-1].strip())
                timestamp = datetime.now()
                return timestamp, weight
            except:
                return None, None
        return None, None

    def logging_thread(self, start_time):
        """Separate thread for continuous logging"""
        while self.running:
            line = self.read_data()
            if line:
                print(line)

                # Detect calibration mode
                if "Start calibration" in line or "place your known mass" in line:
                    self.calibration_mode = True
                elif "End calibration" in line:
                    self.calibration_mode = False

                # Log weight data (only when not calibrating)
                if not self.calibration_mode:
                    timestamp, weight = self.parse_weight(line)
                    if timestamp and weight is not None:
                        self.data.append({
                            'Timestamp': timestamp,
                            'Time_Seconds': round(time.time() - start_time, 3),
                            'Weight_g': weight
                        })
            time.sleep(0.01)

    def log_data(self):
        """Log data with interactive commands"""
        print("\n=== Data Logging Started ===")
        print("\nCommands:")
        print("  t     - Tare (zero) the scale")
        print("  r     - Recalibrate (starts calibration process)")
        print("  c     - Change calibration factor")
        print("  s     - Show current statistics")
        print("  q     - Quit and save data")
        print("  [any] - During calibration, type values (100.0, y, n, etc.)")
        print("\nType command and press Enter:\n")

        start_time = time.time()
        self.running = True

        # Start logging in separate thread
        log_thread = threading.Thread(target=self.logging_thread, args=(start_time,))
        log_thread.daemon = True
        log_thread.start()

        # Main thread handles user input
        try:
            while True:
                user_input = input().strip()

                # During calibration, send everything directly
                if self.calibration_mode:
                    self.arduino.write(f"{user_input}\n".encode())
                    print(f"→ Sent: {user_input}")
                    continue

                # Normal command mode
                command = user_input.lower()

                if command == 't':
                    self.arduino.write(b't')
                    print("→ Tare command sent")

                elif command == 'r':
                    self.arduino.write(b'r')
                    self.calibration_mode = True
                    print("→ Entering calibration mode...")
                    print("   Follow Arduino instructions above")

                elif command == 'c':
                    self.arduino.write(b'c')
                    self.calibration_mode = True
                    print("→ Entering calibration edit mode...")

                elif command == 's':
                    self.show_stats()

                elif command == 'q':
                    print("\nStopping data logging...")
                    break

                # If not a recognized command, send it anyway
                elif len(user_input) > 0:
                    self.arduino.write(f"{user_input}\n".encode())
                    print(f"→ Sent: {user_input}")

        except KeyboardInterrupt:
            print("\n\nStopping data logging...")

        self.running = False
        time.sleep(0.5)
        self.save_to_excel()

    def show_stats(self):
        """Display current statistics"""
        if not self.data:
            print("→ No data collected yet")
            return

        df = pd.DataFrame(self.data)
        print(f"\n→ Current Statistics:")
        print(f"   Readings: {len(df)}")
        print(f"   Duration: {df['Time_Seconds'].max():.2f} seconds")
        print(f"   Current: {df['Weight_g'].iloc[-1]:.2f} g")
        print(f"   Min: {df['Weight_g'].min():.2f} g")
        print(f"   Max: {df['Weight_g'].max():.2f} g")
        print(f"   Avg: {df['Weight_g'].mean():.2f} g\n")

    def save_to_excel(self):
        """Save collected data to Excel file"""
        if not self.data:
            print("No data collected!")
            return

        df = pd.DataFrame(self.data)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"thrust_data_{timestamp}.xlsx"

        # Create Excel writer with auto-formatting
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Thrust Data')

            # Get the worksheet
            worksheet = writer.sheets['Thrust Data']

            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                worksheet.column_dimensions[column_letter].width = adjusted_width

        print(f"\n✓ Data saved to: {filename}")
        print(f"  Total readings: {len(df)}")
        print(f"  Duration: {df['Time_Seconds'].max():.2f} seconds")
        if len(df) > 0:
            print(f"  Min weight: {df['Weight_g'].min():.2f} g")
            print(f"  Max weight: {df['Weight_g'].max():.2f} g")
            print(f"  Avg weight: {df['Weight_g'].mean():.2f} g")

    def close(self):
        """Close serial connection"""
        self.running = False
        time.sleep(0.5)
        self.arduino.close()
        print("Connection closed")


# Main program
if __name__ == "__main__":
    print("=== Load Cell Data Logger ===\n")

    try:
        logger = LoadCellLogger(ARDUINO_PORT, BAUD_RATE)
        logger.log_data()

    except serial.SerialException as e:
        print(f"\n❌ Error: Could not connect to {ARDUINO_PORT}")
        print(f"   {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()
    finally:
        try:
            logger.close()
        except:
            pass