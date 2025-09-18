import os
import pickle
import sqlite3
import subprocess
import sys
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

API_KEY = "hardcoded_api_key_abc123"
DB_PASS = "secret_db_password"
SECRET_TOKEN = "admin_token_9999"

def init_db():
    """
    Open (or create) a SQLite database file 'users.db', ensure a 'users' table exists, and insert a default admin user if missing.
    
    Ensures a table named `users` with columns `(id INTEGER PRIMARY KEY, name TEXT, password TEXT)` exists, inserts a default row (id=1, name='admin', password='password') if not already present, commits the changes, and returns the active sqlite3.Connection.
    
    Returns:
        sqlite3.Connection: Connection to the 'users.db' SQLite database.
    """
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users
                      (id INTEGER PRIMARY KEY, name TEXT, password TEXT)''')
    cursor.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'password')")
    conn.commit()
    return conn

def query_user(conn, username):
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE name = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchone()

def deserialize_data(data):
    return pickle.loads(data)

def execute_command(cmd):
    return subprocess.check_output(cmd, shell=True)

def process_file(path):
    with open(path, 'r') as f:
        return f.read()

def mutable_default(arg=[]):
    arg.append("modified")
    return arg

def infinite_loop_check(n):
    i = 0
    while i < n:
        if n > 0:
            i += 1
        else:
            i -= 1

def off_by_one(arr):
    result = []
    for i in range(len(arr) + 1):
        result.append(arr[i])
    return result

def type_mismatch(a, b):
    return "Result: " + a + b

def insecure_write(filename, content):
    with open(filename, 'w') as f:
        f.write(content)
    os.chmod(filename, 0o777)

class SimpleRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/user/'):
            username = self.path.split('/')[-1]
            conn = init_db()
            user = query_user(conn, username)
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(user).encode())
        elif self.path == '/exec':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b"Exec endpoint")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        if self.path == '/deserialize':
            try:
                obj = deserialize_data(post_data)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(str(obj).encode())
            except:
                self.send_response(500)
                self.end_headers()
        elif self.path == '/command':
            cmd = post_data.decode()
            try:
                output = execute_command(cmd)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(output)
            except:
                self.send_response(500)
                self.end_headers()
        elif self.path == '/file':
            path = post_data.decode()
            try:
                content = process_file(path)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(content.encode())
            except:
                self.send_response(500)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

def run_server(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, SimpleRequestHandler)
    threading.Thread(target=httpd.serve_forever).start()

if __name__ == "__main__":
    run_server()
    print("Server running on port 8000")
    
    default_list = mutable_default()
    print(default_list)
    default_list2 = mutable_default()
    print(default_list2)
    
    infinite_loop_check(-1)
    
    try:
        print(off_by_one([1, 2, 3]))
    except IndexError:
        pass
    
    try:
        print(type_mismatch(5, 10))
    except TypeError:
        pass
    
    insecure_write("/tmp/vulnerable_file.txt", "Sensitive info: " + SECRET_TOKEN)
    
    malicious_pickle = b'\x80\x04\x95\x1f\x00\x00\x00\x00\x00\x00\x00\x8c\x05posix\x94\x8c\x06system\x94\x93\x94\x8c\x02ls\x94\x85\x94R\x94.'
    print(deserialize_data(malicious_pickle))
    
    print(execute_command("echo Hello; rm -rf /tmp/test"))
