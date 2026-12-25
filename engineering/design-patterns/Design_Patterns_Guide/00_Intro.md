# 🎨 Design Patterns for Mobile Engineering

> **A master guide to Gang of Four (GoF) design patterns and modern Android architectural patterns implemented in idiomatic Kotlin.**

---

## 🏛️ Overview & Classification

Design patterns provide battle-tested solutions to common software design problems. In mobile development, applying the right design pattern ensures decoupling, testability, and maintainability across large multi-module codebases.

```mermaid
graph TD
    DP[Mobile Design Patterns] --> C[1. Creational Patterns]
    DP --> S[2. Structural Patterns]
    DP --> B[3. Behavioral Patterns]
    DP --> A[4. Architectural Patterns]
    DP --> M[5. Android-Specific Patterns]

    C --> C1[Singleton, Factory, Abstract Factory, Builder, Prototype, Dependency Injection]
    S --> S1[Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy]
    B --> B1[Observer, Strategy, Command, Chain of Responsibility, State, Memento, Mediator, Template Method, Iterator, Visitor]
    A --> A1[MVC, MVP, MVVM, MVI, Clean Architecture]
    M --> M1[Repository, Builder DSL, ViewHolder, Service Locator]
```

---

## 📑 Core Chapters in this Guide

| Chapter | Topic | Highlights |
|:---|:---|:---|
| **[02. Creational Patterns](./02_Creational_Patterns.md)** | Object Creation | Singleton, Factory Method, Abstract Factory, Builder, Prototype, Dependency Injection. |
| **[03. Structural Patterns](./03_Structural_Patterns.md)** | Class & Object Composition | Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy. |
| **[04. Behavioral Patterns](./04_Behavioral_Patterns.md)** | Communication & Flow | Observer, Strategy, Command, Chain of Responsibility, State, Memento, Mediator, Template Method, Iterator, Visitor. |
| **[05. Architectural Patterns](./05_Architectural_Patterns.md)** | App-Level Structure | MVC, MVP, MVVM vs MVI (Unidirectional Data Flow), Clean Architecture layer separation. |
| **[06. Android-Specific Patterns](./06_Android-Specific_Patterns.md)** | Platform Idiosyncrasies | Repository pattern with offline caching, Kotlin DSL Builder, `RecyclerView` ViewHolder, Service Locator. |
| **[07. Best Practices](./07_Best_Practices.md)** | Production Guidelines | Avoiding anti-patterns (God Objects, Over-engineering, Premature Abstraction). |
