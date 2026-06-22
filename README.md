# ARCHIVE DE PROJET ETUDIANT
Laboratoire Docker Compose cherchant à démontrer le fonctionnement des attaques de type ARP poisoning et DNS Spoofing.
Sera peut être mis à jour par la suite.



# Description des failles exploitées

## DNS SPOOFING

### Contexte
L'attaque principale de cette démonstration. Globalement tombée en désuétude depuis l'implémentation des mesures de sécurité du protocole DNS moderne (randomisation des ports, numéro de séquence, DNS over TLS etc...) mais toujours exploitable dans certaines situations.
### Fonctionnement
L'objectif est d'intercepter une requête DNS, et de répondre avant le serveur légitime avec une réponse forgée, et de guider ainsi l'utilisateur ou le service sur un serveur que l'on contrôle, et d’enchaîner ensuite un vol d'indentifiants, une attaque de fishing, ou autre. 

Elle peut être réalisée en "brute force", soit envoyer des milliers de réponses DNS illégitimes, en espérant tomber sur le bon numéro de séquence et le bon port de retour, ce qui est mathématiquement très improbable, et rend cette méthode difficilement viable actuellement, sans mentionner très bruyante.

On peut également intercepter la requête DNS (à la condition que celle-ci circule en clair) et forger une réponse parfaite. Cela est donc beaucoup moins bruyant, et bien plus fiable, mais implique d'intercepter un paquet qui ne nous est pas destiné. 
De nombreuses méthodes sont envisageables, j'ai choisi de chaîner le DNS spoofing avec une attaque par empoisonnement ARP.

## ARP POISONING

### Contexte
Attaque d'une grande simplicité, et encore viable de nos jours. 
Son périmètre est cependant limitée, car ne fonctionnant qu'à la couche 2, il n'est pas possible de l'utiliser pour créer une communication illégitime entre deux appareils situés sur deux réseaux différents.
### Fonctionnement
L'objectif est d'envoyer des réponses ARP non sollicitées à un client, ou un serveur, afin qu'il mette à jour sa table ARP de manière erronée, et envoie ses paquets vers autre machines que celle qu'il cherchait à joindre originellement. 

# Environnement

## Contexte

On considère un petit réseau d'entreprise, avec, pour ce qui nous intéresse pour cette démonstration, un réseau LAN et un réseau SERVEUR sur deux plages d'IP distinctes (voir ci-après pour le détail), liées par un routeur. Le parc est basé sur des machines DEBIAN. Deux serveurs sont en production, un serveur DNS interne, et un serveur FTP, pour les fichiers de l'entreprise.


- LAN : 192.168.1.0/24
	- CLIENT : 192.168.100.50
	- INTRUDER-SCAPY : 192.168.100.101

- SERVEUR : 192.168.100.0/24
	- SERVEUR DNS : 192.168.100.252
	- SERVEUR FTP : 192.168.100.253

Un attaquant parvient à connecter un poste au réseau LAN. On peut imaginer une connexion à un réseau WIFI mal sécurisé, ou l'introduction d'un appareil directement dans les locaux de l'entreprise.

L'objectif de l'attaquant est de voler les identifiants de connexion d'un utilisateur, afin d'accéder au fichiers du serveur de l'entreprise. Une reconnaissance a permis d'obtenir l'information suivante :  Un utilisateur en particulier, du nom de Damien, possède des informations sensibles sur son partage. C'est celui-ci qui sera visé en priorité.

## Parc informatique
### Poste client
Poste par défaut, utilisé dans le scénario par un utilisateur pour accéder à un serveur FTP.
Le client est configuré pour utiliser le DNS interne (192.168.100.252), situé dans un VLAN serveur, pour résoudre le nom de domaine du serveur FTP (ftp-server.interne).
On considère une utilisation par un utilisateur non technique, qui n'utilise donc que le nom du serveur. Cela laisse également plus de flexibilité à l'équipe technique pour l'administration du réseau et des serveurs.


> [!NOTE] Note
> Différents outils sont installés sur le conteneur client, la plupart sont des outils de test, et ne sont pas censés être utilisés par l'utilisateur. Les seuls qui comptent sont ftp et nano. 


### Serveur DNS
Un serveur DNS Bind9 très simple, il ne résout que ftp-server.interne sur l'IP 192.168.100.253, et son propre nom (dns-server) en 192.168.100.252.

Deux forwarders sont configurés (1.1.1.1 et 8.8.8.8) afin de permettre la navigation web.

A des fins d'exemple, le serveur écoute et autorise des requêtes de n'importe quelle source. Dans une situation réelle, le serveur n'écouterais et n'autoriserais probablement des requêtes que depuis la LAN.


### Faux serveur FTP
Le conteneur exécute un script python imitant un serveur FTP. Le script écoute sur le port 21 depuis n'importe quelle adresse, et lorsqu'il reçoit une demande, invite l'utilisateur à entrer ses identifiants et mot de passe. Dans une situation réelle, l'utilisateur serait simplement redirigé vers le véritable serveur FTP, une fois les identifiants récupérés, afin de camoufler l'attaque en un simple bug. Pour des raisons de visualisation et de dramatisation, j'ai fait afficher une bannière un peu caricaturale en ASCII art, et affiché le mot de passe entré par l'utilisateur.  


### Serveur FTP
Serveur FTP par défaut, avec l'utilisateur damien:supersecurepassword et quelques dossiers. Fait office de placeholder pour le serveur FTP légitime que l'on cherche à usurper.

### Intruder-Scapy
La machine malveillante performant l'attaque. L'attaquant est dans le réseau LAN, et utilise deux scripts, un pour réaliser un ARP poisonning et un autre pour intercepter es requêtes DNS envoyées par le client ciblé.
J'active la fonction de forwarding afin de ne pas interrompre les connexions une fois l'empoisonnement réussi, mais je bloque les requêtes DNS, afin d'éviter que le serveur DNS légitime ne puisse envoyer une réponse qui casserait l'effet de mon ARP poisoning et du DNS spoofing.

### Routeur
Simule le fonctionnement d'un routeur simple. Je ne cherche pas à contourner de pare feux, ni n'ai recours à un transfert de données suspecte entre les deux VLANs, il n'y a donc pas de filtrage particulier, mais un simple routage entre le réseau 192.168.1.0/24 et 192.168.100.0/24. 

# Attaque

## Chaîne d'attaque
### Etape 1 - ARP Poisoning
Empoisonner la table ARP du client en utilisant une réponse ARP forgée par scapyy, envoyée par le poste attaquant, afin de faire transiter les requêtes destinées au routeur, vers la machine attaquante. Le script malveillant empoisonne la table toutes les secondes, afin de maintenir son état, et d'éviter d'avoir à empoisonner le routeur pour qu'il maintienne également l'empoisonnement sur le client.

![[Pasted image 20260621145926.png]]

> [!NOTE] Attention
> Le conteneur ignore les réponses liées à un noeud inconnu. Il faut d'abord qu'il y ai eu une communication entre le client et le routeur pour que l'empoisonnement fonctionne.

### Etape 2 - Interception de requête DNS
La machine malveillante est maintenant située entre le client et l'extérieur (ici, le réseau serveurs et la WAN). 
J'utilise l'option sniff() de scapy, permettant d'écouter les paquets, même si ils ne me sont pas destinés.

### Etape 3 - DNS Spoofing
Scapy récupère la requête DNS, et forge une réponse à partir des informations présentes dans la demande. Le paquet forgé est ensuite envoyé, avec le bon numéro de séquence et sur le bon port de retour, la réponse DNS est donc acceptée.

### Etape 4 - Vol des identifiants
Attendre que l'utilisateur se connecte au faux serveur FTP, et récupérer le mot de passe. Rediriger ensuite la communication vers le véritable serveur FTP pour cacher l'attaque (alternativement, afficher la bannière malveillante et afficher le mot de passe volé pour un effet plus dramatique.)


## Notes

Dans la présente démonstration, comme le serveur malveillant est situé dans le même réseau que le client (ce qui est nécessaire pour envoyer des réponses ARP) il serait possible d'avoir recours à un ARP poisoning pour rediriger directement la requête vers le serveur FTP malveillant (le client empoisonné consulte son cache DNS, ou interroge le serveur et apprend que ftp-serveur correspond à l'IP 192.168.100.253. Il interroge ensuite sa table ARP empoisonnée et envoie les paquet à l'adresse MAC du serveur malveillant.). L'étape du DNS spoofing est donc, dans cet exemple, superflux. Cependant, l'accès au DNS du client permet tout de même plus de flexibilité, car permettrait une attaque plus poussée, en redirigeant une requête web vers un serveur externe malveillant et donc du fishing, ou autres attaques web. En plus d'être pédagogiquement plus enrichissant.

