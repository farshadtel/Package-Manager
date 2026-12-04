from dataStructers.Stack import Stack
from dataStructers.doublylinkedlist import LinkedList


class CommandHistory:
    def __init__(self):
        self.records = Stack[str]()

    def push(self, command: str):
        self.records.push(command)

    def get_all(self):
        result = LinkedList[str]()
        temp = Stack[str]()

        while not self.records.is_empty():
            cmd = self.records.pop()
            result.append(cmd)
            temp.push(cmd)

        while not temp.is_empty():
            self.records.push(temp.pop())

        return result