from scapy.all import *
import os
import subprocess
import re
import struct
import socketserver
import socket
    
class MyUDPHandler(socketserver.BaseRequestHandler):
    def setup(self):
        self.shw = struct.unpack_from('>6s',self.request[0], 6)[0].hex()
        self.tid = struct.unpack_from('>4s', self.request[0], 46)[0].hex()
        self.type = struct.unpack_from('>c', self.request[0], 284)[0].hex()
    def handle(self):
        data = self.request[0]
        print(self.type)
        socket = self.request[1]
        print(f"{self.client_address[0]} wrote:")
        print(data)
        print(socket)
class MyUDPServer(socketserver.UDPServer):
    """
    Overriden:
        - address_family
        - socket_type
        - verify_request
        - server_activate
    Reason:
        address_family & socket_type:
            gain low level access
        verify_request:
            verify port numbers for DHCP server
        server_activate:
            declare variables related to offer and ack
    """
    
    address_family = socket.AF_PACKET
    allow_reuse_port = True
    socket_type = socket.SOCK_RAW
    def server_activate(self):
        self.nid = b'\x0A.\x00.\x00.\x00'
        self.bid = b'\x0A.\xFF.\xFF.\xFF'
        self.mask = b'\xFF.\xFF.\xFF.\x00'
        self.pool = set()
        self.router = b'\x0A.\x00.\x00.\x01'
        for i in range(3,255):
            self.pool.add(i)
        self.lease = 1800
        self.renewal = 900
        self.rebinding = 1575
        self.serverip = b'\x0A.\x00.\x00.\x02'
    def verify_request(self, request, client_address):
        if struct.unpack_from('>c', request[0], 35)[0] == b'D' and struct.unpack_from('>c', request[0], 37)[0] == b'C':
            return True
        else:
            return False
#test
device = subprocess.run(["ifconfig"], capture_output=True, text = True)
hw = re.search("..:..:..:..:..:..", device.stdout)
ipaddr = re.search(r"[0-9]*\.[0-9]*\.[0-9]*\.[0-9]*", device.stdout, re.DOTALL)
print(ipaddr.group())
print(hw.group())
HOST, PORT = "eth0", 0x0800

with MyUDPServer((HOST, PORT), MyUDPHandler) as server:
    server.serve_forever()




