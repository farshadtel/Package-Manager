from typing import Generic, TypeVar
from dataStructures.node import Node

T = TypeVar("T")


class Queue(Generic[T]):
    def __init__(self):
        self.front = None
        self.rear = None
        self.count = 0

    def isEmpty(self):
        return self.front is None

    def enqueue(self, data: T):
        newNode = Node(data)
        if self.rear is None:
            self.front = newNode
            self.rear = newNode
        else:
            self.rear.next = newNode
            self.rear = newNode
        self.count += 1

    def dequeue(self):
        if self.front is None:
            return None
        data = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.count -= 1
        return data

    def peek(self):
        if self.front is None:
            return None
        return self.front.data

    def size(self):
        return self.count
