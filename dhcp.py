from scapy.all import *
import os
import subprocess
import re
import socketserver
class MyUDPHandler(socketserver.BaseRequestHandler):
    def handle(self):
        data = self.request[0].strip()
        socket = self.request[1]
        print(f"{self.client_address[0]} wrote:")
        print(data)
        socket.sendto(data.upper(), self.client_address)


device = subprocess.run(["ifconfig"], capture_output=True, text = True)
hw = re.search("..:..:..:..:..:..", device.stdout)
ipaddr = re.search("...\....\....\....", device.stdout)
print(ipaddr.group())
print(hw.group())
HOST, PORT = ipaddr.group(), 9999
with socketserver.UDPServer((HOST, PORT), MyUDPHandler) as server:
    server.serve_forever()


#pkt = Ether(dst = "52:54:00:4f:34:84")/IP(src = "192.168.125.135", dst = "192.168.125.136")/ICMP(type = 8, code = 0, id = os.getpid())/"hello world"
#sendp(pkt)
#print(pkt.show())

