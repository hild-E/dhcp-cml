from scapy.all import *
import os
import subprocess
import re
import socketserver
class MyUDPHandler(socketserver.BaseRequestHandler):
    def handle(self):
        data = self.request[0]
        print(data)
        socket = self.request[1]
        print(f"{self.client_address[0]} wrote:")
        print(data)
        socket.sendto(data.upper(), self.client_address)
class MyUDPServer(socketserver.UDPServer):
    def verify_request(self, request, client_address):
        if re.fullmatch(rb'\x01.*', request[0], re.DOTALL):
            return True
        else:
            return True

device = subprocess.run(["ifconfig"], capture_output=True, text = True)
hw = re.search("..:..:..:..:..:..", device.stdout)
ipaddr = re.search(r"[0-9]*\.[0-9]*\.[0-9]*\.[0-9]*", device.stdout, re.DOTALL)
print(ipaddr.group())
print(hw.group())
HOST, PORT = ipaddr.group(0), 67
with MyUDPServer((HOST, PORT), MyUDPHandler) as server:
    server.serve_forever()


#pkt = Ether(dst = "52:54:00:4f:34:84")/IP(src = "192.168.125.135", dst = "192.168.125.136")/ICMP(type = 8, code = 0, id = os.getpid())/"hello world"
#sendp(pkt)

print(pkt.show())

