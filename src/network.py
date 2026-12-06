# ============================================================
# Program: Network Connection Manager
# Description:
#   Handles the network connection between the two players of
#   an online session. The host creates a Server that listens
#   for the other player, and the joining player creates a
#   Client that connects to the host. Each Connection sends
#   messages as JSON and receives them on a background thread,
#   storing them in a queue until the game reads them. Also
#   finds the host's local IP address and converts between IP
#   addresses and shorter session codes.
#
# Programmer: John Platkowski
# Date Created: 11/8/2026
# Last Revised: 12/4/2026
#
# Revisions:
#   11/8/2026  - Created the Server class to host online
#                sessions.
#   11/13/2026 - Added the Client and Connection classes for
#                sending and receiving messages, session IP
#                lookup, and handling of disconnects and
#                invalid messages.
#   11/19/2026 - Fixed connection setup and message validation.
#   12/4/2026  - Added closing of connections and session codes
#                that encode the host's IP address.
#
# Preconditions:
#   - The host must be reachable by the other player on port
#     5555.
#   - The host must create the Server before the other player
#     tries to connect.
#   - Messages must be dictionaries that can be converted to
#     JSON and include a "type" key.
#   - Session codes must be created from an IPv4 address.
#
# Postconditions:
#   - The host accepts one player and creates a Connection.
#   - Messages sent by one player are queued for the other
#     player.
#   - Invalid messages are discarded when messages are read.
#   - Connections and sockets are closed when a session ends.
#
# Errors:
#   - If port 5555 is unavailable, creating the Server raises
#     an OSError.
#   - Failed or timed out connection attempts return False
#     instead of raising an error.
#   - Lost connections mark the Connection as disconnected
#     rather than crashing the game.
#   - Session codes that are not 8 valid hexadecimal
#     characters raise a ValueError when decoded.
#   - If no network is available, the local IP address falls
#     back to 127.0.0.1.
#
# Major Blocks:
#   - Server: Listens for and accepts the other player, and
#     closes the host socket.
#   - Client: Connects to the host using the session IP.
#   - Session ID Helpers: Finds the local IP address and
#     converts between IP addresses and session codes.
#   - Connection: Sends messages, receives them on a background
#     thread, validates them, and closes the socket.
# ============================================================

import socket
import queue
import threading
import json

#Port the host listens on for the other player
PORT = 5555

#Created by the host, waits for the other player to connect
#Nickan Safi 11/13/26: add connection activity checks
class Server:
    def __init__(self):
        self.connection = None
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(("", PORT))
        self.socket.listen(1)
        self.socket.setblocking(False)

    #Wait for a player trying to connect, return true once connected
    def accept(self):
        if self.connection is None:
            try:
                sock, address = self.socket.accept()
                self.connection = Connection(sock)
            except BlockingIOError:
                return False
        return True
    #Tyler - 12/4/2026
    #Close connection
    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None
        try:
            self.socket.close()
        except OSError:
            return False

#Trey - 11/13/2026
#class representing a client
class Client:
    def __init__(self, address):
        self.address = address
        self.connection = None
    
    #try to connect to the host, returns true if succesful, returns false on failure
    def connect(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            sock.settimeout(3)
            sock.connect((self.address, PORT))

            self.connection = Connection(sock)
            return True
        except OSError:
            sock.close()
            self.connection = None
            return False


#Trey - 11/13/2026
#Return local ip address, it will be used as the session ID
def getIP():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        s.close()
        return "127.0.0.1"


#Jack Larson 12/4/2026
#added code conversion for ips
def getGameCode(ip):
    hexval = ""
    for seg in ip.split('.'):
        hexval += f"{int(seg):02X}"
    return hexval.upper()

def decodeIP(code):
    segs = []
    for i in range(4):
       segs.append(str(int(code[i*2:i*2+2],16)))
    return ".".join(segs)



#Tyler Oswald - November 13th
#This class handles sending and receiving messages
class Connection:
    def __init__(self, sock):
        self.sock = sock
        self.sock.setblocking(True)
        #Queue that will hold messages between get calls
        self.messageQueue = queue.Queue()
        self.connected = True
        #Run listening thread in the background
        threading.Thread(target=self.listen, daemon=True).start()
    #Send a message in the format of a dict
    #Example usage: send({"type": "message_type", "key": "value"})
    def send(self, message):
        try:
            self.sock.sendall((json.dumps(message) + "\n").encode())
        except OSError:
            self.connected = False
    #Tyler - 12/4/2026
    #Close socket
    def close(self):
        self.connected = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
            self.sock.close()
        except OSError:
            return False
    #Background thread to receive messages from the other client
    def listen(self):
        try:
            #Loop over all the messsages received by the socket
            for message in self.sock.makefile("rb"):
                try:
                    #Add each message to the queue
                    self.messageQueue.put(json.loads(message))
                except ValueError:
                    pass
        #Nickan Safi 11/13/26: do not crash on timeout
        except TimeoutError:
            pass
        #Nickan Safi 11/13/26: do not crash on connection reset
        except ConnectionResetError:
            pass
        except OSError:
            pass
        self.connected = False
    #Method for getting all the messages that are currently in the queue
    #Nickan Safi 11/13/26: use validity check for messages
    def getMessages(self):
        received = []
        while not self.messageQueue.empty():
            m = self.messageQueue.get()
            if self.isValid(m):
                received.append(m)
            else:
                print("Invalid message received", repr(m))
        return received

    #Nickan Safi 11/13/26: add validity check for messages
    def isValid(self, m):
        if not isinstance(m, dict) or "type" not in m:
            return False

        if m["type"] == "value":
            if "value" not in m:
                return False

        return True