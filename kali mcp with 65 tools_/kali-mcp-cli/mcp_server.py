#!/usr/bin/env python3
import asyncio
import json
import subprocess
import logging
import sys
from typing import Dict, Any, List
from datetime import datetime
import socket
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class KaliMCPServer:
    def __init__(self, host='0.0.0.0', port=None):
        # Use MCP_PORT environment variable if available, otherwise default to 3000
        self.port = port or int(os.environ.get('MCP_PORT', '3000'))
        self.host = host
        self.tools = {
            'nmap_scan': self.nmap_scan,
            'nikto_scan': self.nikto_scan,
            'sqlmap_scan': self.sqlmap_scan,
            'gobuster_scan': self.gobuster_scan,
            'hydra_attack': self.hydra_attack,
            'execute_command': self.execute_command,
            'list_tools': self.list_tools,
            'network_info': self.network_info,
            'port_scan': self.port_scan,
            'vulnerability_scan': self.vulnerability_scan
        }
        
    async def execute_command(self, command: str, timeout: int = 60) -> Dict[str, Any]:
        """Execute a shell command with timeout"""
        try:
            logger.info(f"Executing command: {command}")
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=timeout)
                return {
                    'success': True,
                    'stdout': stdout.decode('utf-8', errors='ignore'),
                    'stderr': stderr.decode('utf-8', errors='ignore'),
                    'return_code': process.returncode
                }
            except asyncio.TimeoutError:
                process.kill()
                return {
                    'success': False,
                    'error': f'Command timed out after {timeout} seconds',
                    'stdout': '',
                    'stderr': ''
                }
                
        except Exception as e:
            logger.error(f"Error executing command: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'stdout': '',
                'stderr': ''
            }

    async def nmap_scan(self, target: str, scan_type: str = 'basic') -> Dict[str, Any]:
        """Perform nmap scan on target"""
        scan_commands = {
            'basic': f'nmap {target}',
            'syn': f'nmap -sS {target}',
            'version': f'nmap -sV {target}',
            'os': f'nmap -O {target}',
            'aggressive': f'nmap -A {target}',
            'stealth': f'nmap -sS -T2 {target}',
            'udp': f'nmap -sU {target}'
        }
        
        command = scan_commands.get(scan_type, scan_commands['basic'])
        return await self.execute_command(command, timeout=300)

    async def nikto_scan(self, target: str) -> Dict[str, Any]:
        """Perform Nikto web vulnerability scan"""
        command = f'nikto -h {target}'
        return await self.execute_command(command, timeout=600)

    async def sqlmap_scan(self, url: str, additional_params: str = '') -> Dict[str, Any]:
        """Perform SQLMap scan"""
        command = f'sqlmap -u "{url}" --batch {additional_params}'
        return await self.execute_command(command, timeout=300)

    async def gobuster_scan(self, url: str, wordlist: str = '/usr/share/wordlists/dirb/common.txt') -> Dict[str, Any]:
        """Perform directory enumeration with Gobuster"""
        command = f'gobuster dir -u {url} -w {wordlist} -q'
        return await self.execute_command(command, timeout=300)

    async def hydra_attack(self, target: str, service: str, username: str, password_list: str) -> Dict[str, Any]:
        """Perform brute force attack with Hydra"""
        command = f'hydra -l {username} -P {password_list} {target} {service}'
        return await self.execute_command(command, timeout=600)

    async def list_tools(self) -> Dict[str, Any]:
        """List available penetration testing tools"""
        tools_info = {
            'nmap_scan': 'Network discovery and security auditing',
            'nikto_scan': 'Web server scanner',
            'sqlmap_scan': 'SQL injection testing tool',
            'gobuster_scan': 'Directory/file enumeration',
            'hydra_attack': 'Network logon cracker',
            'execute_command': 'Execute custom shell commands',
            'network_info': 'Get network interface information',
            'port_scan': 'Quick port scanning',
            'vulnerability_scan': 'Basic vulnerability assessment'
        }
        return {'success': True, 'tools': tools_info}

    async def network_info(self) -> Dict[str, Any]:
        """Get network interface information"""
        command = 'ip addr show && echo "=== ROUTING ===" && ip route show'
        return await self.execute_command(command)

    async def port_scan(self, target: str, ports: str = '1-1000') -> Dict[str, Any]:
        """Quick port scan"""
        command = f'nmap -p {ports} --open {target}'
        return await self.execute_command(command, timeout=120)

    async def vulnerability_scan(self, target: str) -> Dict[str, Any]:
        """Basic vulnerability scan"""
        command = f'nmap --script vuln {target}'
        return await self.execute_command(command, timeout=300)

    async def handle_mcp_stdio(self):
        """Handle MCP communication via stdio"""
        logger.info("Starting MCP server in stdio mode")
        
        while True:
            try:
                # Read from stdin
                line = sys.stdin.readline().strip()
                if not line:
                    continue
                    
                request = json.loads(line)
                logger.info(f"Received MCP request: {request}")
                
                if request.get('method') == 'tools/list':
                    tools_list = await self.list_tools()
                    response = {
                        'jsonrpc': '2.0',
                        'id': request.get('id', 1),
                        'result': {
                            'tools': [
                                {
                                    'name': name,
                                    'description': desc,
                                    'inputSchema': {
                                        'type': 'object',
                                        'properties': {}
                                    }
                                } for name, desc in tools_list['tools'].items()
                            ]
                        }
                    }
                
                elif request.get('method') == 'tools/call':
                    tool_name = request['params']['name']
                    arguments = request['params'].get('arguments', {})
                    
                    if tool_name in self.tools:
                        result = await self.tools[tool_name](**arguments)
                        response = {
                            'jsonrpc': '2.0',
                            'id': request.get('id', 1),
                            'result': {
                                'content': [{
                                    'type': 'text',
                                    'text': f"Tool: {tool_name}\n"
                                           f"Success: {result.get('success', False)}\n"
                                           f"Output:\n{result.get('stdout', '')}\n"
                                           f"Errors:\n{result.get('stderr', '')}\n"
                                           f"Error: {result.get('error', 'None')}"
                                }]
                            }
                        }
                    else:
                        response = {
                            'jsonrpc': '2.0',
                            'id': request.get('id', 1),
                            'error': {
                                'code': -32601,
                                'message': f'Tool not found: {tool_name}'
                            }
                        }
                
                else:
                    response = {
                        'jsonrpc': '2.0',
                        'id': request.get('id', 1),
                        'result': {
                            'content': [{
                                'type': 'text',
                                'text': 'Kali Linux MCP Server is running. Use tools/list to see available tools.'
                            }]
                        }
                    }
                
                # Send response
                print(json.dumps(response))
                sys.stdout.flush()
                
            except json.JSONDecodeError:
                logger.error("Invalid JSON received")
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Error in MCP stdio handler: {str(e)}")
                error_response = {
                    'jsonrpc': '2.0',
                    'id': 1,
                    'error': {
                        'code': -32603,
                        'message': str(e)
                    }
                }
                print(json.dumps(error_response))
                sys.stdout.flush()

    async def handle_client(self, reader, writer):
        """Handle incoming client connections"""
        client_addr = writer.get_extra_info('peername')
        logger.info(f"Client connected from {client_addr}")
        
        try:
            while True:
                data = await reader.read(8192)
                if not data:
                    break
                
                try:
                    request = json.loads(data.decode())
                    logger.info(f"Received request: {request}")
                    
                    if request.get('method') == 'tools/call':
                        tool_name = request['params']['name']
                        arguments = request['params'].get('arguments', {})
                        
                        if tool_name in self.tools:
                            result = await self.tools[tool_name](**arguments)
                            response = {
                                'jsonrpc': '2.0',
                                'id': request.get('id', 1),
                                'result': {
                                    'content': [{
                                        'type': 'text',
                                        'text': f"Tool: {tool_name}\n"
                                               f"Success: {result.get('success', False)}\n"
                                               f"Output:\n{result.get('stdout', '')}\n"
                                               f"Errors:\n{result.get('stderr', '')}\n"
                                               f"Error: {result.get('error', 'None')}"
                                    }]
                                }
                            }
                        else:
                            response = {
                                'jsonrpc': '2.0',
                                'id': request.get('id', 1),
                                'error': {
                                    'code': -32601,
                                    'message': f'Tool not found: {tool_name}'
                                }
                            }
                    
                    elif request.get('method') == 'tools/list':
                        tools_list = await self.list_tools()
                        response = {
                            'jsonrpc': '2.0',
                            'id': request.get('id', 1),
                            'result': {
                                'tools': [
                                    {
                                        'name': name,
                                        'description': desc
                                    } for name, desc in tools_list['tools'].items()
                                ]
                            }
                        }
                    
                    else:
                        response = {
                            'jsonrpc': '2.0',
                            'id': request.get('id', 1),
                            'result': {
                                'content': [{
                                    'type': 'text',
                                    'text': 'Kali Linux MCP Server is running. Use tools/list to see available tools.'
                                }]
                            }
                        }
                    
                    response_data = json.dumps(response).encode()
                    writer.write(response_data)
                    await writer.drain()
                    
                except json.JSONDecodeError:
                    logger.error("Invalid JSON received")
                except Exception as e:
                    logger.error(f"Error processing request: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Client connection error: {str(e)}")
        finally:
            writer.close()
            await writer.wait_closed()
            logger.info(f"Client {client_addr} disconnected")

    async def start_server(self):
        """Start the MCP server"""
        logger.info(f"Starting Kali Linux MCP Server on {self.host}:{self.port}")
        
        server = await asyncio.start_server(
            self.handle_client,
            self.host,
            self.port
        )
        
        addr = server.sockets[0].getsockname()
        logger.info(f"Server listening on {addr[0]}:{addr[1]}")
        
        # Print server information
        print(f"""
=== Kali Linux MCP Server Started ===
Host: {self.host}
Port: {self.port}
Tools Available: {len(self.tools)}

Add this to your Claude Desktop config:
{{
  "mcpServers": {{
    "kali-security-tools": {{
      "command": "docker",
      "args": ["exec", "-i", "kali-mcp-server", "python3", "/app/mcp_server.py", "--stdio"],
      "env": {{
        "MCP_PORT": "3000"
      }}
    }}
  }}
}}
        """)
        
        async with server:
            await server.serve_forever()

if __name__ == "__main__":
    server = KaliMCPServer()
    
    # Check if running in stdio mode (when called by Claude Desktop)
    if len(sys.argv) > 1 and sys.argv[1] == '--stdio':
        try:
            asyncio.run(server.handle_mcp_stdio())
        except KeyboardInterrupt:
            logger.info("MCP server stopped by user")
    else:
        # Run in server mode for testing
        try:
            asyncio.run(server.start_server())
        except KeyboardInterrupt:
            logger.info("Server stopped by user")
        except Exception as e:
            logger.error(f"Server error: {str(e)}")