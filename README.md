# Student SOAP Service

A basic SOAP 1.1 web service (Spyne) with a Zeep client that exercises its CRUD operations:
`addStudent`, `getStudent`, `updateStudent`, `deleteStudent`.

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```
python server.py     # WSDL at http://localhost:8000/?wsdl
python client.py     # in a second terminal; runs 7 test calls and prints the SOAP XML
```
