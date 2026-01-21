FROM tobix/pywine:3.11

ENV WINEDEBUG=-all
ENV WINEPREFIX=/opt/wineprefix

# Install basic tools
RUN apt-get update && apt-get install -y git zip python3 python3-pip python3-venv && apt-get clean

# Install Python dependencies for FFMBeater and DTI Processor
# We install into the Wine environment
RUN wine python -m pip install --upgrade pip
RUN wine python -m pip install \
    pandas \
    openpyxl \
    PySide6 \
    pyqtdarktheme \
    qdarktheme \
    pyinstaller

WORKDIR /build
