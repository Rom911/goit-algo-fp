# -*- coding: utf-8 -*-
# task_1.py — Однозв'язний список: реверс, сортування, злиття

# Запуск прикладу:
# python task_1.py

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Optional, Tuple

@dataclass
class Node:
    value: Any
    next: Optional["Node"] = None

class SinglyLinkedList:
    def __init__(self) -> None:
        self.head: Optional[Node] = None

    def append(self, value: Any) -> None:
        new_node = Node(value)
        if not self.head:
            self.head = new_node
            return
        cur = self.head
        while cur.next:
            cur = cur.next
        cur.next = new_node

    @classmethod
    def from_iterable(cls, items: Iterable[Any]) -> "SinglyLinkedList":
        sll = cls()
        for item in items:
            sll.append(item)
        return sll

    def to_list(self) -> list[Any]:
        out = []
        cur = self.head
        while cur:
            out.append(cur.value)
            cur = cur.next
        return out

    def __iter__(self):
        cur = self.head
        while cur:
            yield cur.value
            cur = cur.next

    def reverse(self) -> None:
        prev = None
        cur = self.head
        while cur:
            nxt = cur.next
            cur.next = prev
            prev = cur
            cur = nxt
        self.head = prev

    def sort_insertion(self, key: Callable[[Any], Any] = lambda x: x) -> None:
        sorted_head: Optional[Node] = None
        cur = self.head
        while cur:
            nxt = cur.next
            if sorted_head is None or key(cur.value) < key(sorted_head.value):
                cur.next = sorted_head
                sorted_head = cur
            else:
                pos = sorted_head
                while pos.next and key(pos.next.value) <= key(cur.value):
                    pos = pos.next
                cur.next = pos.next
                pos.next = cur
            cur = nxt
        self.head = sorted_head

    def sort_merge(self, key: Callable[[Any], Any] = lambda x: x) -> None:
        def split(head: Optional[Node]) -> Tuple[Optional[Node], Optional[Node]]:
            if head is None or head.next is None:
                return head, None
            slow, fast = head, head.next
            while fast and fast.next:
                slow = slow.next  # type: ignore
                fast = fast.next.next
            mid = slow.next      # type: ignore
            slow.next = None     # type: ignore
            return head, mid

        def merge(a: Optional[Node], b: Optional[Node]) -> Optional[Node]:
            dummy = Node(None)
            tail = dummy
            while a and b:
                if key(a.value) <= key(b.value):
                    tail.next, a = a, a.next
                else:
                    tail.next, b = b, b.next
                tail = tail.next
            tail.next = a if a else b
            return dummy.next

        def mergesort(head: Optional[Node]) -> Optional[Node]:
            if head is None or head.next is None:
                return head
            left, right = split(head)
            left_sorted = mergesort(left)
            right_sorted = mergesort(right)
            return merge(left_sorted, right_sorted)

        self.head = mergesort(self.head)

    @staticmethod
    def merge_two_sorted(a: "SinglyLinkedList", b: "SinglyLinkedList",
                         key: Callable[[Any], Any] = lambda x: x) -> "SinglyLinkedList":
        pa, pb = a.head, b.head
        dummy = Node(None)
        tail = dummy
        while pa and pb:
            if key(pa.value) <= key(pb.value):
                tail.next, pa = pa, pa.next
            else:
                tail.next, pb = pb, pb.next
            tail = tail.next
        tail.next = pa if pa else pb
        a.head = None
        b.head = None
        out = SinglyLinkedList()
        out.head = dummy.next
        return out

if __name__ == "__main__":
    sll = SinglyLinkedList.from_iterable([4, 1, 3, 2, 5])
    print("Початковий:", sll.to_list())
    sll.reverse()
    print("Після reverse():", sll.to_list())
    sll.sort_insertion()
    print("Після sort_insertion():", sll.to_list())
    sll2 = SinglyLinkedList.from_iterable([7, 0, 3, 3, 9, 1])
    sll2.sort_merge()
    print("Після sort_merge():", sll2.to_list())
    a = SinglyLinkedList.from_iterable([1, 3, 4, 10])
    b = SinglyLinkedList.from_iterable([2, 3, 5, 11])
    merged = SinglyLinkedList.merge_two_sorted(a, b)
    print("Merged:", merged.to_list())
