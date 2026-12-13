from scapy.all import *
import os
import subprocess
import re
import struct
import socketserver
import socket
class MyUDPHandler(socketserver.BaseRequestHandler):
    def setup(self):
        self.shw = struct.unpack_from('>6s',self.request[0], 6)
    def handle(self):
        data = self.request[0]
        print(self.shw)
        socket = self.request[1]
        print(f"{self.client_address[0]} wrote:")
        print(data)
        print(socket)
        socket.sendto(data.upper(), self.client_address)
class MyUDPServer(socketserver.UDPServer):
    """
    Overriden:
        - UDPServer
        - address_family
        - socket_type
        - verify_request
    """
    
    address_family = socket.AF_PACKET
    allow_reuse_port = True
    socket_type = socket.SOCK_RAW
    def verify_request(self, request, client_address):
        if re.fullmatch(rb'\x01.*', request[0], re.DOTALL):
            return True
        else:
            return True
#test
device = subprocess.run(["ifconfig"], capture_output=True, text = True)
hw = re.search("..:..:..:..:..:..", device.stdout)
ipaddr = re.search(r"[0-9]*\.[0-9]*\.[0-9]*\.[0-9]*", device.stdout, re.DOTALL)
print(ipaddr.group())
print(hw.group())
HOST, PORT = "eth0", 0x0800

with MyUDPServer((HOST, PORT), MyUDPHandler) as server:
    server.serve_forever()




