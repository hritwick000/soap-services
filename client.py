"""
Student SOAP Client
-------------------
Calls every operation of the Student SOAP Service using Zeep, and prints
the raw SOAP request and response XML for each call.

Start the server first (python server.py), then run:  python client.py
"""

from lxml import etree
from zeep import Client
from zeep.exceptions import Fault
from zeep.helpers import serialize_object
from zeep.plugins import HistoryPlugin

WSDL_URL = "http://localhost:8000/?wsdl"

history = HistoryPlugin()
client = Client(WSDL_URL, plugins=[history])
service = client.service

passed = 0
failed = 0


def show_xml():
    """Print the last SOAP request and response envelopes."""
    for label, entry in (("SOAP REQUEST", history.last_sent), ("SOAP RESPONSE", history.last_received)):
        print(f"\n--- {label} ---")
        print(etree.tostring(entry["envelope"], pretty_print=True, encoding="unicode").strip())


def run_test(title, call, expect_fault=False):
    global passed, failed
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)
    try:
        result = call()
        show_xml()
        print("\nResult:", serialize_object(result))
        ok = not expect_fault
    except Fault as fault:
        show_xml()
        print("\nSOAP Fault:", fault.message)
        ok = expect_fault
    print("Status:", "PASS" if ok else "FAIL")
    if ok:
        passed += 1
    else:
        failed += 1


print("Connected to:", WSDL_URL)

run_test("TEST 1: addStudent (id=101)",
         lambda: service.addStudent(student={
             "id": 101, "name": "Rahul Sharma", "age": 21,
             "course": "B.Tech CSE", "email": "rahul@example.com"}))

run_test("TEST 2: addStudent (id=102)",
         lambda: service.addStudent(student={
             "id": 102, "name": "Priya Singh", "age": 22,
             "course": "MCA", "email": "priya@example.com"}))

run_test("TEST 3: getStudent (id=101)",
         lambda: service.getStudent(id=101))

run_test("TEST 4: updateStudent (id=101, change course and email)",
         lambda: service.updateStudent(student={
             "id": 101, "name": "Rahul Sharma", "age": 21,
             "course": "M.Tech CSE", "email": "rahul.sharma@example.com"}))

run_test("TEST 5: getStudent (id=101) - verify update",
         lambda: service.getStudent(id=101))

run_test("TEST 6: deleteStudent (id=102)",
         lambda: service.deleteStudent(id=102))

run_test("TEST 7: getStudent (id=102) - should return a SOAP Fault after delete",
         lambda: service.getStudent(id=102), expect_fault=True)

print("\n" + "=" * 70)
print(f"RESULT: {passed} passed, {failed} failed out of {passed + failed} tests")
print("=" * 70)
