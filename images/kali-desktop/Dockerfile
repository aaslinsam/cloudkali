FROM kalilinux/kali-rolling

# Update package lists and install required packages
RUN apt-get update && apt-get install -y \
    kali-desktop-xfce \
    x11vnc \
    xvfb \
    novnc \
    websockify \
    tightvncserver \
    nmap \
    metasploit-framework \
    wireshark \
    sqlmap \
    hydra \
    john \
    aircrack-ng \
    curl \
    wget \
    git \
    firefox-esr \
    sudo \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user 'student' with password 'student123'
RUN useradd -m -s /bin/bash student && \
    echo 'student:student123' | chpasswd && \
    usermod -aG sudo student

# Set up VNC directory
RUN mkdir -p /home/student/.vnc && \
    chown -R student:student /home/student/.vnc

# Copy entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Expose VNC and noVNC ports
EXPOSE 5900 6080

# Set working directory
WORKDIR /home/student

# Set entrypoint
ENTRYPOINT ["/entrypoint.sh"]
