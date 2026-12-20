# ⚡ Chapter 08: Concurrency, GCD & Swift 6 Safety
> **Targeted for Mid to Staff iOS Engineers**  
> **Core Focus:** Grand Central Dispatch (GCD), Operations & OperationQueue, Modern Swift Concurrency (`async/await`, `TaskGroup`), Thread Safety, and Swift 6 Complete Concurrency.

![Concurrency](https://img.shields.io/badge/Chapter-08_Concurrency-red?style=for-the-badge&logo=swift&logoColor=white)

---

## 📖 Chapter Guide

| Order | Topic | Description |
| :---: | :--- | :--- |
| **01** | **[Grand Central Dispatch (GCD)](./01_gcd.md)** | Serial vs Concurrent queues, `sync` vs `async`, `DispatchGroup`, `DispatchWorkItem`, `DispatchSemaphore`, and Quality of Service (QoS). |
| **02** | **[Operation & OperationQueue](./02_operations.md)** | `Operation` vs. GCD, task dependencies, `maxConcurrentOperationCount`, and sync vs. async `Operation` subclassing. |
| **03** | **[Modern Swift Concurrency](./03_async_await_structured_concurrency.md)** | Structured concurrency, `async/await`, `Task`, `TaskGroup`, cooperative cancellation, and `AsyncSequence`. |
| **04** | **[Thread Safety, Actors & Swift 6](./04_thread_safety_actors_swift6.md)** | Data races vs race conditions, `os_unfair_lock`, GCD Barriers, Actors, Actor Reentrancy Hazard, `Sendable`, and Swift 6 strict mode. |

---

[⬅️ Back to iOS Master Hub](../README.md)
