from dataStructures.stack import Stack
from dataStructures.linkedList import LinkedList


class CommandHistory:
    def __init__(self):
        self.records = Stack[str]()

    def push(self, command: str):
        self.records.push(command)

    def getAll(self):
        result = LinkedList[str]()
        temp = Stack[str]()
        while not self.records.isEmpty():
            cmd = self.records.pop()
            result.append(cmd)
            temp.push(cmd)
        while not temp.isEmpty():
            self.records.push(temp.pop())
        return result
