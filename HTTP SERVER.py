"""
Author name: Uri Mendeleev

Program Name: HTTP SERVER

Date: 02.01.2026

Description: an Http server that connects to a
client - browser receives Get request
and returns a proper Http response
"""

import logging
import socket
import os

ASSERT_DEFAULT = "GET / HTTP/1.1\r\n"
ASSERT_MOVED = "GET /moved HTTP/1.1\r\n"
ASSERT_ERROR = "GET /error HTTP/1.1\r\n"
ASSERT_FORBIDDEN = "GET /forbidden HTTP/1.1\r\n"
GOOD_ASSERT = "GET /random_uri HTTP/1.1\r\n"
BAD_ASSERT = "GET HTTP/1.1 bad\r\n"
QUEUE_SIZE = 10
IP = '0.0.0.0'
PORT = 80
SOCKET_TIMEOUT = 2
WEBROOT = "webroot"
DEFAULT_URI = "index.html"
FORBIDDEN = "/forbidden"
MOVED = "/moved"
ERROR = "/error"
DEFAULT = "/"
STATUS_OK = b"HTTP/1.1 200 OK\r\n"
STATUS_BAD_REQUEST = b"HTTP/1.1 400 BAD REQUEST\r\n\r\n"
STATUS_FORBIDDEN = b"HTTP/1.1 403 FORBIDDEN\r\n\r\n"
STATUS_MOVED = b"HTTP/1.1 302 FOUND\r\n"
STATUS_NOT_FOUND = b"HTTP/1.1 404 NOT FOUND\r\n\r\n"
STATUS_ERROR = b"HTTP/1.1 500 INTERNAL SERVER ERROR\r\n\r\n"

HEADER_CONTENT_LENGTH = "Content-Length: "
HEADER_CONTENT_TYPE = "Content-Type: "
HEADER_LOCATION = "Location: /\r\n"

HEADER_DICT = {
    "html": "text/html;charset=utf-8",
    "jpg": "image/jpeg",
    "css": "text/css",
    "js": "text/javascript; charset=UTF-8",
    "txt": "text/plain",
    "ico": "image/x-icon",
    "gif": "image/jpeg",
    "png": "image/png"
}


def get_file_data(file_name):
    """
    receives file
    name
    :return: file content -
    data
    """
    with open(file_name, "rb") as f:
        return f.read()


def validate_http_request(request):
    """
    receives an http
    Get request
    :return: True and the
    resource if the request is valid
    else returns False and ""
    """
    if not request:
        logging.info("The request is not valid")
        return False, ""

    lines = request.split("\r\n")
    if len(lines) < 1:
        logging.info("The request is not valid")
        return False, ""

    parts = lines[0].split(" ")
    if len(parts) != 3:
        logging.info("The request is not valid")
        return False, ""

    method, uri, protocol = parts
    if method != "GET" or protocol != "HTTP/1.1":
        logging.info("The request is not valid")
        return False, ""

    logging.info("The request is valid")
    return True, uri


def handle_client_request(resource, client_socket):
    """
    receives client socket
    and resource and sends
    a proper Get response with headers
    by the resource
    """
    if resource == "":
        client_socket.send(STATUS_BAD_REQUEST)
    elif resource == FORBIDDEN:
        client_socket.send(STATUS_FORBIDDEN)
    elif resource == MOVED:
        response = STATUS_MOVED + HEADER_LOCATION.encode() + b"Content-Length: 0\r\n\r\n"
        client_socket.send(response)
    elif resource == ERROR:
        client_socket.send(STATUS_ERROR)
    else:
        if resource == DEFAULT:
            uri_path = DEFAULT_URI
        else:
            uri_path = resource.lstrip("/")

        file_path = os.path.join(WEBROOT, uri_path)
        if os.path.isfile(file_path):
            file_extension = file_path.split('.')[-1].lower()
            content_type = HEADER_DICT[file_extension]
            file_data = get_file_data(file_path)
            response = STATUS_OK
            response += f"{HEADER_CONTENT_LENGTH}{len(file_data)}\r\n".encode()
            response += f"{HEADER_CONTENT_TYPE}{content_type}\r\n".encode()
            response += b"\r\n" + file_data
            client_socket.send(response)
        else:
            client_socket.send(STATUS_NOT_FOUND)


def handle_client(client_socket):
    """
    receives client socket
    and receives the
    Get request from the client
    and sends a response
    """
    client_socket.settimeout(SOCKET_TIMEOUT)
    request_data = b""
    while b"\r\n\r\n" not in request_data:
        chunk = client_socket.recv(1024)
        if not chunk:
            break
        request_data += chunk
        logging.info("received Get request from client")

    if request_data:
        decoded_request = request_data.decode('utf-8', errors='ignore')
        is_valid, resource = validate_http_request(decoded_request)
        if is_valid:
            handle_client_request(resource, client_socket)
        else:
            client_socket.send(STATUS_BAD_REQUEST)


def assertions():
    assert validate_http_request(ASSERT_DEFAULT)[0] == True
    assert validate_http_request(ASSERT_ERROR)[0] == True
    assert validate_http_request(ASSERT_MOVED)[0] == True
    assert validate_http_request(ASSERT_FORBIDDEN)[0] == True
    assert validate_http_request(ASSERT_DEFAULT)[0] == True
    assert validate_http_request(GOOD_ASSERT)[0] == True
    assert validate_http_request(GOOD_ASSERT)[1] == "/random_uri"
    assert validate_http_request(BAD_ASSERT)[0] == False
    logging.info("assertions passed successfully")


def main():
    """
    main function: an http server to
    a client - browser and receives
    Get request and responds:
    """
    my_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        my_socket.bind((IP, PORT))
        my_socket.listen(QUEUE_SIZE)
        logging.info("Server is up and running")
        while True:
            client_socket, client_address = my_socket.accept()
            try:
                handle_client(client_socket)
            except socket.error as err:
                logging.info('received socket error on client socket' + str(err))
                print('received socket error on client socket' + str(err))
            finally:
                client_socket.close()
    except socket.error as err:
        print('received socket error on server socket' + str(err))
        logging.info('received socket error on server socket' + str(err))
    finally:
        logging.info("Server has disconnected")
        my_socket.close()


if __name__ == "__main__":
    logging.basicConfig(
        filename="server27.log",
        filemode="a",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s")

    assertions()
    main()
