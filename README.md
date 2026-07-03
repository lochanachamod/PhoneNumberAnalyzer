<h1 align="center">📱 Advanced Phone Number Analyzer</h1>

<p align="center">
  <b>A robust Python Desktop Application for OSINT and phone number analysis.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Tkinter-GUI-000000?style=for-the-badge" alt="Tkinter" />
  <img src="https://img.shields.io/badge/ttkbootstrap-Theme-2ecc71?style=for-the-badge" alt="ttkbootstrap" />
</p>

## 📖 About The Project

This is a standalone Python Graphical User Interface (GUI) application built to perform advanced phone number analysis and intelligence gathering.

The application validates international phone numbers, extracts carrier information, determines geolocations, and generates exportable JSON/TXT intelligence reports. It utilizes a modern, dark-themed UI built on top of standard Tkinter.

## ⚡ Core Features

*   **Modern GUI Interface**: Built entirely with `ttkbootstrap` to provide a beautiful, native-feeling dark mode desktop experience.
*   **Number Validation**: Instant verification of international phone numbers using the Python `phonenumbers` library.
*   **Intelligence Extraction**:
    *   Determines exact country/region location.
    *   Identifies the telecommunications carrier.
    *   Extracts relevant timezones.
*   **Report Generation**: Automatically exports intelligence findings into formatted `.txt` or `.json` files inside the `/reports` directory.
*   **Google Search Integration**: One-click deep OSINT searching directly from the app interface.

## 🛠️ Built With

*   **Python 3**
*   **Tkinter & ttkbootstrap**: For building the modern desktop UI.
*   **phonenumbers**: The core library utilized for parsing, formatting, and validating international phone numbers.
*   **requests & Pillow**: For handling auxiliary data and image rendering.

## 🚀 How to Run

### Prerequisites
Ensure you have Python installed on your system.

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/lochanachamod/PhoneNumberAnalyzer.git
   ```
2. Navigate to the project directory:
   ```bash
   cd PhoneNumberAnalyzer
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Usage
1. Launch the application by running the main Python file:
   ```bash
   python main.py
   ```
2. The GUI window will open. Type any international phone number (e.g., `+9474...`) into the input panel and click **Analyze**.

## 📄 License

This project is open-source and available under the MIT License.
