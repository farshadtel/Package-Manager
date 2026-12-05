from typing import Generic, TypeVar
from dataStructures.node import Node

T = TypeVar("T")


class Stack(Generic[T]):
    def __init__(self):
        self.top = None
        self.count = 0

    def isEmpty(self):
        return self.top is None

    def push(self, data: T):
        newNode = Node(data)
        newNode.next = self.top
        self.top = newNode
        self.count += 1

    def pop(self):
        if self.top is None:
            return None
        data = self.top.data
        self.top = self.top.next
        self.count -= 1
        return data

    def peek(self):
        if self.top is None:
            return None
        return self.top.data

    def size(self):
        return self.count
