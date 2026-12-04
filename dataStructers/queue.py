from typing import Generic, TypeVar
from dataStructers.node import Node

T = TypeVar("T")


class Queue(Generic[T]):
    def __init__(self):
        self.front = None
        self.rear = None
        self.count = 0

    def is_empty(self):
        return self.front is None

    def enqueue(self, data: T):
        new_node = Node(data)
        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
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