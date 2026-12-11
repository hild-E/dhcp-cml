from scapy.all import *
import os
import subprocess

device = subprocess.run(["ifconfig"], capture_output=True, text = True)
print(device.stdout)

#pkt = Ether(dst = "52:54:00:4f:34:84")/IP(src = "192.168.125.135", dst = "192.168.125.136")/ICMP(type = 8, code = 0, id = os.getpid())/"hello world"
#sendp(pkt)
#print(pkt.show())

