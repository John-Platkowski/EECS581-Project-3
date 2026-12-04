#John Platkowski - November 8, 2026
#Handles the connection between the two players of an online session
#Nickan Safi 11/13/26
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