from typing import Generic
from dataStructures.node import Node, T


class LinkedList(Generic[T]):
    def __init__(self):
        self.head = None
        self.tail = None
        self.count = 0

    def isEmpty(self):
        return self.head is None

    def append(self, data: T):
        newNode = Node(data)
        if self.head is None:
            self.head = newNode
            self.tail = newNode
        else:
            self.tail.next = newNode
            newNode.prev = self.tail
            self.tail = newNode
        self.count += 1

    def prepend(self, data: T):
        newNode = Node(data)
        if self.head is None:
            self.head = newNode
            self.tail = newNode
        else:
            newNode.next = self.head
            self.head.prev = newNode
            self.head = newNode
        self.count += 1

    def remove(self, data: T):
        temp = self.head
        while temp is not None:
            if temp.data == data:
                if temp.prev is not None:
                    temp.prev.next = temp.next
                else:
                    self.head = temp.next
                if temp.next is not None:
                    temp.next.prev = temp.prev
                else:
                    self.tail = temp.prev
                self.count -= 1
                return True
            temp = temp.next
        return False

    def contains(self, data: T):
        temp = self.head
        while temp is not None:
            if temp.data == data:
                return True
            temp = temp.next
        return False

    def clear(self):
        self.head = None
        self.tail = None
        self.count = 0

    def size(self):
        return self.count

    def __len__(self):
        return self.count

    def __iter__(self):
        temp = self.head
        while temp is not None:
            yield temp.data
            temp = temp.next
