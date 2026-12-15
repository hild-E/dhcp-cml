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
        print(self.shw)
        self.tid = struct.unpack_from('>4s', self.request[0], 46)[0].hex()
        self.type = struct.unpack_from('>c', self.request[0], 284)[0]
        self.myhw = self.request[1].getsockname()[4].hex()
    def handle(self):
        if(self.type == b'\x01'):
            self.server.offer(self.shw, self.tid)
        else:

            rip = struct.unpack_from('>4s', self.request[0], 287)[0]
            fin = ""
            for i in range(0,4):
                if(isinstance(rip[i], int)):
                    fin += '.' + str(rip[i])
                else:
                    fin += '.' + str(ord(rip[i]))
            fin = fin[1:]

            self.server.ack(self.shw, self.tid, fin)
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
    def offer(self, shw, tid):
        print(shw)
        tid = int(tid, 16)
        ip = self.pool.pop()
        pkt = Ether(
        dst = shw
        )/IP(
        src = self.serverip, dst = ip
        )/UDP(
        sport = 67,dport = 68
        )/BOOTP(
        op = 2, xid = tid, ciaddr = "0.0.0.0", yiaddr = ip, chaddr = shw
        )/DHCP(
        options = [
            ("message-type", 2), 
            ("server_id", self.serverip), 
            ("lease_time", self.lease), 
            ("renewal_time", self.renewal), 
            ("rebinding_time",  self.rebinding), 
            ("subnet_mask", self.mask), 
            ("router", self.router), "end"
        ])
        sendp(pkt, iface = 'eth0')

    def ack(self, shw, tid, fin):
        tid = int(tid, 16)
        pkt = Ether(
        dst = shw
        )/IP(
        src = self.serverip, dst = fin
        )/ UDP(
        sport = 67,dport = 68)/BOOTP(
        op = 2, xid = tid, ciaddr = "0.0.0.0", yiaddr = fin, chaddr = shw
        )/DHCP(
        options = [
            ("message-type", 5), 
            ("server_id", self.serverip), 
            ("lease_time", self.lease), 
            ("renewal_time", self.renewal), 
            ("rebinding_time",  self.rebinding), 
            ("subnet_mask", self.mask), 
            ("router", self.router), "end"
        ])
        sendp(pkt, iface = "eth0")

    def server_activate(self):
        self.nid = '10.0.0.0'
        self.bid = '10.255.255.255'
        self.mask = '255.255.255.0'
        self.pool = set()
        self.router = '10.0.0.1'
        for i in range(3,255):
            self.pool.add(f"10.0.0.{i}")
        self.lease = 1800
        self.renewal = 900
        self.rebinding = 1575
        self.serverip = '10.0.0.2'
    def verify_request(self, request, client_address):
        if struct.unpack_from('>c', request[0], 35)[0] == b'D' and struct.unpack_from('>c', request[0], 37)[0] == b'C':
            return True
        else:
            return False
#test
HOST, PORT = "eth0", 0x0800
with MyUDPServer((HOST, PORT), MyUDPHandler) as server:
    server.serve_forever()




