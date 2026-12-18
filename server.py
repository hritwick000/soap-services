"""
Student SOAP Service (server)
-----------------------------
A basic SOAP 1.1 web service built with Spyne.

Operations:
    addStudent(student)    -> confirmation message
    getStudent(id)         -> Student
    updateStudent(student) -> confirmation message
    deleteStudent(id)      -> confirmation message

Run:   python server.py
WSDL:  http://localhost:8000/?wsdl
"""

import logging
from wsgiref.simple_server import make_server

from spyne import Application, ServiceBase, ComplexModel, Integer, Unicode, rpc
from spyne.error import Fault
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication

HOST = "127.0.0.1"
PORT = 8000
NAMESPACE = "http://example.com/studentservice"

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("StudentService")
logging.getLogger("spyne").setLevel(logging.WARNING)
# Expected client faults (e.g. "not found") are already logged below; hide Spyne's traceback for them
logging.getLogger("spyne.application.client").setLevel(logging.CRITICAL)

# In-memory data store: { student_id: Student }
students = {}


class Student(ComplexModel):
    """Data type exchanged in SOAP messages (appears in the WSDL as a complex type)."""
    __namespace__ = NAMESPACE

    id = Integer(min_occurs=1, nillable=False)
    name = Unicode(min_occurs=1, nillable=False)
    age = Integer
    course = Unicode
    email = Unicode


class StudentService(ServiceBase):
    """Each @rpc method below becomes one SOAP operation in the WSDL."""

    @rpc(Student, _returns=Unicode)
    def addStudent(ctx, student):
        if student.id in students:
            log.info("addStudent    -> FAILED: id %s already exists", student.id)
            raise Fault(faultcode="Client.DuplicateStudent",
                        faultstring=f"Student with id {student.id} already exists")
        students[student.id] = student
        log.info("addStudent    -> added id=%s name=%s", student.id, student.name)
        return f"Student {student.id} added successfully"

    @rpc(Integer, _returns=Student)
    def getStudent(ctx, id):
        if id not in students:
            log.info("getStudent    -> FAILED: id %s not found", id)
            raise Fault(faultcode="Client.StudentNotFound",
                        faultstring=f"Student with id {id} not found")
        log.info("getStudent    -> returned id=%s", id)
        return students[id]

    @rpc(Student, _returns=Unicode)
    def updateStudent(ctx, student):
        if student.id not in students:
            log.info("updateStudent -> FAILED: id %s not found", student.id)
            raise Fault(faultcode="Client.StudentNotFound",
                        faultstring=f"Student with id {student.id} not found")
        students[student.id] = student
        log.info("updateStudent -> updated id=%s", student.id)
        return f"Student {student.id} updated successfully"

    @rpc(Integer, _returns=Unicode)
    def deleteStudent(ctx, id):
        if id not in students:
            log.info("deleteStudent -> FAILED: id %s not found", id)
            raise Fault(faultcode="Client.StudentNotFound",
                        faultstring=f"Student with id {id} not found")
        del students[id]
        log.info("deleteStudent -> deleted id=%s", id)
        return f"Student {id} deleted successfully"


application = Application(
    [StudentService],
    tns=NAMESPACE,
    name="StudentService",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11(),
)

if __name__ == "__main__":
    wsgi_app = WsgiApplication(application)
    server = make_server(HOST, PORT, wsgi_app)
    log.info("Student SOAP Service running at http://%s:%s", HOST, PORT)
    log.info("WSDL available at http://localhost:%s/?wsdl", PORT)
    log.info("Press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Server stopped")
