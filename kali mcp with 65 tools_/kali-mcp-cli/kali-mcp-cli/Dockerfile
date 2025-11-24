# Dockerfile — robust installs: try every package but skip failures so build doesn't abort
FROM kalilinux/kali-rolling:latest

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Fix Kali repositories and update
RUN echo "deb http://http.kali.org/kali kali-rolling main contrib non-free non-free-firmware" > /etc/apt/sources.list && \
    echo "deb-src http://http.kali.org/kali kali-rolling main contrib non-free non-free-firmware" >> /etc/apt/sources.list

# Set environment variables for non-interactive installation
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=UTC

# Minimal update and core utils
RUN apt-get update -y && apt-get upgrade -y && \
    apt-get install -y --no-install-recommends apt-transport-https ca-certificates gnupg2 wget curl sudo python3 python3-pip git bash-completion procps && \
    rm -rf /var/lib/apt/lists/*

# Helper script: attempt apt-get install per-package; don't fail build on missing packages.
# Usage: /usr/local/bin/apt-install-robust.sh pkg1 pkg2 ...
RUN cat > /usr/local/bin/apt-install-robust.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
if [ $# -eq 0 ]; then
  echo "No packages specified"; exit 0
fi

# Refresh index once to reduce repeated updates
apt-get update -y || true

SKIPPED=()
INSTALLED=()

for pkg in "$@"; do
  echo ">>> TRY INSTALL: $pkg"
  # Try install the package; if fails, mark skipped and continue
  if apt-get install -y --no-install-recommends "$pkg"; then
    echo "+++ INSTALLED: $pkg"
    INSTALLED+=("$pkg")
  else
    echo "--- SKIP/MISSING: $pkg"
    SKIPPED+=("$pkg")
    # try to fix broken deps and continue
    apt-get -f install -y || true
    dpkg --configure -a || true
  fi
done

echo "SUMMARY: installed (${#INSTALLED[@]}), skipped (${#SKIPPED[@]})"
if [ ${#SKIPPED[@]} -gt 0 ]; then
  echo "SKIPPED LIST: ${SKIPPED[*]}"
fi
# Clean caches to keep layers smaller
apt-get clean || true
rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*
EOF
RUN chmod +x /usr/local/bin/apt-install-robust.sh

# ----------------------------
# Now attempt to install every package group you provided.
# Each apt group uses apt-install-robust.sh to avoid failing the build.
# ----------------------------

# Update once before heavy installs
RUN apt-get update -y && rm -rf /var/lib/apt/lists/*

# Install complete Kali Linux metapackages (will try and skip any missing)
RUN /usr/local/bin/apt-install-robust.sh \
    kali-linux-everything \
    kali-tools-top10 \
    kali-tools-information-gathering \
    kali-tools-vulnerability \
    kali-tools-web \
    kali-tools-database \
    kali-tools-passwords \
    kali-tools-wireless \
    kali-tools-reverse-engineering \
    kali-tools-exploitation \
    kali-tools-social-engineering \
    kali-tools-sniffing-spoofing \
    kali-tools-post-exploitation \
    kali-tools-forensics \
    kali-tools-hardware \
    kali-tools-crypto-stego \
    kali-tools-reporting \
    kali-tools-gpu \
    kali-tools-rfid \
    kali-tools-sdr \
    kali-tools-voip \
    kali-tools-windows-resources

# Install GUI environment and tools (original list)
RUN /usr/local/bin/apt-install-robust.sh \
    kali-desktop-xfce \
    xorg \
    xrdp \
    tigervnc-standalone-server \
    tigervnc-tools \
    novnc \
    websockify \
    firefox-esr \
    burpsuite \
    owasp-zap \
    wireshark \
    ghidra \
    ida-free \
    radare2 \
    gdb \
    maltego \
    recon-ng \
    bloodhound \
    armitage \
    cobalt-strike \
    social-engineer-toolkit \
    beef-xss \
    webscarab \
    paros \
    w3af \
    skipfish

# Metasploit framework & DB (install only, DO NOT start services here)
RUN /usr/local/bin/apt-install-robust.sh \
    metasploit-framework \
    metasploit-payloads \
    armitage \
    postgresql \
    postgresql-contrib

# Additional pentest tools
RUN /usr/local/bin/apt-install-robust.sh \
    nmap \
    masscan \
    zmap \
    unicornscan \
    hping3 \
    arping \
    fping \
    netdiscover \
    arp-scan \
    p0f \
    ettercap-text-only \
    ettercap-graphical \
    dsniff \
    tcpdump \
    tshark \
    wireshark-qt \
    ssldump \
    sslscan \
    testssl.sh \
    nikto \
    dirb \
    dirbuster \
    gobuster \
    wfuzz \
    ffuf \
    feroxbuster \
    whatweb \
    wafw00f \
    wpscan \
    joomscan \
    droopescan \
    sqlmap \
    commix \
    xsser \
    beef-xss \
    webscarab \
    paros \
    w3af-console \
    skipfish \
    wapiti \
    openvas \
    greenbone-security-assistant \
    lynis \
    chkrootkit \
    rkhunter \
    clamav \
    clamav-daemon

# Password cracking tools
RUN /usr/local/bin/apt-install-robust.sh \
    john \
    hashcat \
    hashcat-utils \
    hydra \
    medusa \
    ncrack \
    patator \
    crowbar \
    brutespray \
    thc-pptp-bruter \
    ophcrack \
    samdump2 \
    pwdump \
    mimikatz \
    responder \
    impacket-scripts \
    crackmapexec \
    kerbrute \
    ldapdomaindump \
    bloodhound.py \
    powershell \
    empire \
    covenant \
    cewl \
    crunch \
    cupp \
    maskprocessor \
    hashid \
    hash-identifier

# Wireless security tools
RUN /usr/local/bin/apt-install-robust.sh \
    aircrack-ng \
    wifite \
    reaver \
    pixiewps \
    bully \
    cowpatty \
    pyrit \
    kismet \
    kismet-plugins \
    hostapd \
    dnsmasq \
    hcxdumptool \
    hcxtools \
    wifiite2 \
    airgeddon \
    fluxion \
    linssid \
    wavemon \
    macchanger \
    spooftooph

# Forensics & steganography
RUN /usr/local/bin/apt-install-robust.sh \
    binwalk \
    foremost \
    scalpel \
    sleuthkit \
    autopsy \
    volatility3 \
    volatility \
    yara \
    strings \
    hexedit \
    xxd \
    bless \
    steghide \
    stegosuite \
    outguess \
    stegcracker \
    exiftool \
    pdfcrack \
    fcrackzip \
    rarcrack \
    unrar \
    p7zip \
    john-data \
    bulk-extractor \
    ddrescue \
    dc3dd \
    guymager \
    afflib-tools

# Information gathering
RUN /usr/local/bin/apt-install-robust.sh \
    theharvester \
    recon-ng \
    maltego \
    dmitry \
    whatweb \
    enum4linux \
    smbclient \
    nbtscan \
    onesixtyone \
    snmp \
    dnsrecon \
    dnsenum \
    fierce \
    dnsmap \
    dnstwist \
    sublist3r \
    amass \
    subfinder \
    assetfinder \
    httpx \
    nuclei \
    naabu \
    shodan \
    censys \
    photon \
    spiderfoot \
    osrframework \
    sherlock \
    maigret \
    social-analyzer

# Reverse engineering
RUN /usr/local/bin/apt-install-robust.sh \
    ghidra \
    radare2 \
    rizin \
    cutter \
    gdb \
    gdb-peda \
    pwndbg \
    gef \
    objdump \
    strings \
    ltrace \
    strace \
    hexdump \
    xxd \
    binutils \
    binwalk \
    upx-ucl \
    ida-free \
    jadx \
    apktool \
    dex2jar \
    smali \
    baksmali \
    androguard \
    mobsf

# Exploitation and related tools
RUN /usr/local/bin/apt-install-robust.sh \
    metasploit-framework \
    armitage \
    cobalt-strike \
    social-engineer-toolkit \
    beef-xss \
    empire \
    covenant \
    powershell-empire \
    unicorn \
    venom \
    shellter \
    evilginx2 \
    gophish \
    king-phisher \
    setoolkit \
    fluxion \
    wifiphisher \
    bettercap \
    mitm6 \
    responder \
    impacket-scripts \
    crackmapexec \
    bloodhound

# Database assessment tools
RUN /usr/local/bin/apt-install-robust.sh \
    sqlmap \
    sqlninja \
    bbqsql \
    jsql-injection \
    hexorbase \
    oscanner \
    sidguesser \
    tnscmd10g \
    odat \
    dbpwaudit

# VOIP tools
RUN /usr/local/bin/apt-install-robust.sh \
    enumiax \
    iaxflood \
    inviteflood \
    protos-sip \
    rtpbreak \
    rtpinsertsound \
    rtpmixsound \
    sctpscan \
    siparmyknife \
    sipp \
    sipvicious \
    svcrack \
    svcrash \
    svmap \
    svreport \
    svwar

# Hardware hacking
RUN /usr/local/bin/apt-install-robust.sh \
    arduino \
    dfu-util \
    minicom \
    openocd \
    screen \
    flashrom \
    ft232r-bitbang \
    galosh \
    glasgow \
    urjtag

# SDR
RUN /usr/local/bin/apt-install-robust.sh \
    gnuradio \
    gqrx-sdr \
    hackrf \
    rtl-sdr \
    uhd-host \
    cubicsdr \
    sdrpp \
    inspectrum \
    dump1090-fa \
    multimon-ng \
    kalibrate-rtl

# Additional utilities
RUN /usr/local/bin/apt-install-robust.sh \
    proxychains4 \
    tor \
    i2p \
    freenet \
    macchanger \
    spooftooph \
    dnsutils \
    whois \
    traceroute \
    mtr \
    iperf3 \
    netcat-openbsd \
    socat \
    ncat \
    pv \
    tree \
    htop \
    tmux \
    screen \
    vim \
    nano \
    git \
    curl \
    wget \
    python3 \
    python3-pip \
    ruby \
    golang \
    nodejs \
    npm

# Install Python packages for security tools (pip)
RUN pip3 install --no-cache-dir \
    scapy \
    requests \
    beautifulsoup4 \
    lxml \
    selenium \
    paramiko \
    pycrypto \
    pycryptodome \
    cryptography \
    pyopenssl \
    impacket \
    ldap3 \
    python-nmap \
    python-masscan \
    shodan \
    censys \
    virustotal-api \
    pwntools \
    ropper \
    capstone \
    keystone-engine \
    unicorn \
    angr \
    z3-solver \
    yara-python \
    volatility3 \
    rekall || true

# Install wordlists/packages that exist
RUN /usr/local/bin/apt-install-robust.sh \
    wordlists \
    seclists \
    dirb \
    dirbuster \
    wfuzz \
    rockyou || true

# Attempt rockyou download (best-effort)
RUN mkdir -p /usr/share/wordlists && \
    cd /usr/share/wordlists && \
    wget -O rockyou.txt.gz https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt || true && \
    gunzip -f rockyou.txt.gz || true

# Setup VNC and remote access
RUN mkdir -p /root/.vnc && \
    echo "kali" | vncpasswd -f > /root/.vnc/passwd && \
    chmod 600 /root/.vnc/passwd

# Create working directory
WORKDIR /app

# Create comprehensive MCP server with ALL tools (unchanged)
RUN cat > /app/mcp_server.py << 'EOF'
#!/usr/bin/env python3
import asyncio
import json
import subprocess
import logging
import sys
import os
import glob
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComprehensiveKaliServer:
    def __init__(self):
        # Auto-discover all installed tools
        self.tools = self.discover_tools()

    def discover_tools(self):
        """Automatically discover all available tools"""
        tools = {}
        
        # Common Kali tool locations
        tool_paths = ['/usr/bin', '/usr/local/bin', '/opt', '/usr/share']
        
        # Predefined tool categories with their binaries
        tool_categories = {
            # Network Discovery
            'nmap': {'cmd': 'nmap', 'params': ['target', 'options']},
            'masscan': {'cmd': 'masscan', 'params': ['target', 'ports']},
            'zmap': {'cmd': 'zmap', 'params': ['target', 'port']},
            'unicornscan': {'cmd': 'unicornscan', 'params': ['target']},
            'hping3': {'cmd': 'hping3', 'params': ['target', 'options']},
            'netdiscover': {'cmd': 'netdiscover', 'params': ['interface']},
            'arp_scan': {'cmd': 'arp-scan', 'params': ['target']},
            
            # Web Application Testing
            'nikto': {'cmd': 'nikto', 'params': ['target']},
            'dirb': {'cmd': 'dirb', 'params': ['url', 'wordlist']},
            'gobuster': {'cmd': 'gobuster', 'params': ['mode', 'url', 'wordlist']},
            'wpscan': {'cmd': 'wpscan', 'params': ['url']},
            'whatweb': {'cmd': 'whatweb', 'params': ['target']},
            'wafw00f': {'cmd': 'wafw00f', 'params': ['url']},
            'sqlmap': {'cmd': 'sqlmap', 'params': ['url', 'options']},
            'commix': {'cmd': 'commix', 'params': ['url']},
            'wfuzz': {'cmd': 'wfuzz', 'params': ['url', 'wordlist']},
            
            # Password Attacks
            'john': {'cmd': 'john', 'params': ['hash_file', 'options']},
            'hashcat': {'cmd': 'hashcat', 'params': ['hash', 'wordlist', 'mode']},
            'hydra': {'cmd': 'hydra', 'params': ['target', 'service', 'username', 'password_list']},
            'medusa': {'cmd': 'medusa', 'params': ['target', 'service', 'username', 'password_list']},
            'ncrack': {'cmd': 'ncrack', 'params': ['target', 'service']},
            'cewl': {'cmd': 'cewl', 'params': ['url']},
            'crunch': {'cmd': 'crunch', 'params': ['min', 'max', 'charset']},
            
            # Wireless Security
            'aircrack_ng': {'cmd': 'aircrack-ng', 'params': ['capture_file']},
            'airodump_ng': {'cmd': 'airodump-ng', 'params': ['interface']},
            'aireplay_ng': {'cmd': 'aireplay-ng', 'params': ['interface', 'options']},
            'wifite': {'cmd': 'wifite', 'params': ['interface']},
            'reaver': {'cmd': 'reaver', 'params': ['interface', 'bssid']},
            'kismet': {'cmd': 'kismet', 'params': ['interface']},
            
            # Information Gathering
            'theharvester': {'cmd': 'theharvester', 'params': ['domain', 'source']},
            'recon_ng': {'cmd': 'recon-ng', 'params': ['domain']},
            'maltego': {'cmd': 'maltego', 'params': ['target']},
            'dmitry': {'cmd': 'dmitry', 'params': ['target']},
            'enum4linux': {'cmd': 'enum4linux', 'params': ['target']},
            'smbclient': {'cmd': 'smbclient', 'params': ['target']},
            'nbtscan': {'cmd': 'nbtscan', 'params': ['target']},
            'dnsrecon': {'cmd': 'dnsrecon', 'params': ['domain']},
            'dnsenum': {'cmd': 'dnsenum', 'params': ['domain']},
            'fierce': {'cmd': 'fierce', 'params': ['domain']},
            'sublist3r': {'cmd': 'sublist3r', 'params': ['domain']},
            
            # Forensics
            'binwalk': {'cmd': 'binwalk', 'params': ['file']},
            'foremost': {'cmd': 'foremost', 'params': ['file']},
            'volatility': {'cmd': 'volatility', 'params': ['memory_dump', 'profile']},
            'strings': {'cmd': 'strings', 'params': ['file']},
            'autopsy': {'cmd': 'autopsy', 'params': ['case_dir']},
            
            # Steganography
            'steghide': {'cmd': 'steghide', 'params': ['file', 'passphrase']},
            'exiftool': {'cmd': 'exiftool', 'params': ['file']},
            'outguess': {'cmd': 'outguess', 'params': ['file']},
            
            # Reverse Engineering
            'ghidra': {'cmd': 'ghidra', 'params': ['file']},
            'radare2': {'cmd': 'radare2', 'params': ['file']},
            'gdb': {'cmd': 'gdb', 'params': ['binary']},
            'objdump': {'cmd': 'objdump', 'params': ['file', 'options']},
            'ltrace': {'cmd': 'ltrace', 'params': ['binary']},
            'strace': {'cmd': 'strace', 'params': ['binary']},
            
            # Metasploit
            'msfconsole': {'cmd': 'msfconsole', 'params': ['resource_file']},
            'msfvenom': {'cmd': 'msfvenom', 'params': ['payload', 'lhost', 'lport', 'format']},
            
            # System Analysis
            'lynis': {'cmd': 'lynis', 'params': ['mode']},
            'chkrootkit': {'cmd': 'chkrootkit', 'params': []},
            'rkhunter': {'cmd': 'rkhunter', 'params': ['mode']},
            'clamav': {'cmd': 'clamscan', 'params': ['path']},
            
            # Network Analysis
            'tcpdump': {'cmd': 'tcpdump', 'params': ['interface', 'filter']},
            'tshark': {'cmd': 'tshark', 'params': ['interface', 'filter']},
            'ettercap': {'cmd': 'ettercap', 'params': ['interface', 'targets']},
            
            # Custom command execution
            'execute_command': {'cmd': 'custom', 'params': ['command']},
            'metasploit_command': {'cmd': 'msfconsole', 'params': ['command']},
            'nmap_custom': {'cmd': 'nmap', 'params': ['target', 'custom_options']},
        }
        
        # Check which tools are actually installed
        for tool_name, tool_info in tool_categories.items():
            if tool_info['cmd'] != 'custom':
                if subprocess.run(['which', tool_info['cmd']], capture_output=True).returncode == 0:
                    tools[tool_name] = {
                        'func': self.execute_tool,
                        'cmd': tool_info['cmd'],
                        'params': tool_info['params']
                    }
            else:
                tools[tool_name] = {
                    'func': self.execute_custom_command,
                    'cmd': tool_info['cmd'],
                    'params': tool_info['params']
                }
        
        return tools

    async def execute_tool(self, **kwargs):
        """Execute any Kali tool with parameters"""
        tool_name = kwargs.get('tool_name', '')
        if tool_name not in self.tools:
            return {'success': False, 'error': 'Tool not found'}
        
        tool_info = self.tools[tool_name]
        cmd = tool_info['cmd']
        
        # Build command based on parameters
        command_parts = [cmd]
        
        # Add parameters based on tool requirements
        for param in tool_info['params']:
            if param in kwargs and kwargs[param]:
                command_parts.append(str(kwargs[param]))
        
        command = ' '.join(command_parts)
        return await self.execute_command(command)

    async def execute_custom_command(self, command: str) -> Dict[str, Any]:
        """Execute custom shell command"""
        return await self.execute_command(command)

    async def execute_command(self, command: str, timeout: int = 300) -> Dict[str, Any]:
        """Execute shell command with timeout"""
        try:
            logger.info(f"Executing: {command}")
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=timeout)
            return {
                'success': True,
                'stdout': stdout.decode('utf-8', errors='ignore'),
                'stderr': stderr.decode('utf-8', errors='ignore'),
                'return_code': process.returncode
            }
        except Exception as e:
            logger.error(f"Command execution error: {str(e)}")
            return {'success': False, 'error': str(e), 'stdout': '', 'stderr': ''}

    def run_stdio(self):
        """Main MCP stdio loop"""
        logger.info(f"Starting comprehensive Kali server with {len(self.tools)} tools")
        
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                    
                line = line.strip()
                if not line:
                    continue
                
                request = json.loads(line)
                
                if request.get('method') == 'initialize':
                    response = {
                        'jsonrpc': '2.0',
                        'id': request.get('id'),
                        'result': {
                            'protocolVersion': '2025-06-18',
                            'capabilities': {'tools': {'listChanged': True}},
                            'serverInfo': {'name': 'comprehensive-kali', 'version': '3.0.0'}
                        }
                    }
                
                elif request.get('method') == 'notifications/initialized':
                    continue
                
                elif request.get('method') == 'tools/list':
                    tools_list = []
                    for tool_name, tool_info in self.tools.items():
                        properties = {}
                        required = []
                        
                        for param in tool_info['params']:
                            properties[param] = {
                                'type': 'string',
                                'description': f'{param} parameter for {tool_name}'
                            }
                            if param in ['target', 'url', 'domain', 'file', 'command']:
                                required.append(param)
                        
                        tools_list.append({
                            'name': tool_name,
                            'description': f'Kali Linux tool: {tool_name} ({tool_info["cmd"]})',
                            'inputSchema': {
                                'type': 'object',
                                'properties': properties,
                                'required': required
                            }
                        })
                    
                    response = {
                        'jsonrpc': '2.0',
                        'id': request.get('id'),
                        'result': {'tools': tools_list}
                    }
                
                elif request.get('method') == 'tools/call':
                    tool_name = request['params']['name']
                    arguments = request['params'].get('arguments', {})
                    arguments['tool_name'] = tool_name
                    
                    if tool_name in self.tools:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        try:
                            result = loop.run_until_complete(self.tools[tool_name]['func'](**arguments))
                        finally:
                            loop.close()
                        
                        response = {
                            'jsonrpc': '2.0',
                            'id': request.get('id'),
                            'result': {
                                'content': [{
                                    'type': 'text',
                                    'text': f"Tool: {tool_name}\nCommand: {self.tools[tool_name]['cmd']}\nSuccess: {result.get('success')}\n\nOutput:\n{result.get('stdout', '')[:10000]}\n\nErrors:\n{result.get('stderr', '')[:5000]}"
                                }]
                            }
                        }
                    else:
                        response = {
                            'jsonrpc': '2.0',
                            'id': request.get('id'),
                            'error': {'code': -32601, 'message': f'Tool not found: {tool_name}'}
                        }
                
                else:
                    response = {
                        'jsonrpc': '2.0',
                        'id': request.get('id'),
                        'result': {'content': [{'type': 'text', 'text': f'Comprehensive Kali Server with {len(self.tools)} tools ready'}]}
                    }
                
                print(json.dumps(response), flush=True)
                
            except json.JSONDecodeError:
                continue
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                print(json.dumps({
                    'jsonrpc': '2.0',
                    'id': 1,
                    'error': {'code': -32603, 'message': str(e)}
                }), flush=True)

if __name__ == "__main__":
    server = ComprehensiveKaliServer()
    if len(sys.argv) > 1 and sys.argv[1] == '--stdio':
        server.run_stdio()
    else:
        print(f"Comprehensive Kali Server with {len(server.tools)} tools available")
        print("Use --stdio flag for MCP mode")
EOF

# Make executable
RUN chmod +x /app/mcp_server.py || true

# NOTE: Do NOT start services during build. Initialize Metasploit DB at runtime in start script.
# Clean up apt caches
RUN apt-get autoremove -y || true && apt-get clean || true && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Create startup script: start services and initialize msfdb at runtime
RUN cat > /app/start_services.sh <<'EOF'
#!/bin/bash
set -euo pipefail
echo "Starting comprehensive Kali services..."
service postgresql start || true
# Initialize msfdb at runtime (best-effort)
if command -v msfdb >/dev/null 2>&1; then
  echo "Attempt msfdb init (runtime) ..."
  msfdb init || true
fi
service ssh start || true
service xrdp start || true
echo "All services started (or best-effort)"
cd /app
python3 mcp_server.py --stdio
EOF

RUN chmod +x /app/start_services.sh

# Expose ports
EXPOSE 3000 3389 5900 4444

# Set default command
CMD ["/app/start_services.sh"]
