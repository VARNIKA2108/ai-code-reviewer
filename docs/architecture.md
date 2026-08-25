# System Architecture

This document details the system design, processing pipelines, and data flows of the **AI Code Reviewer** application.

## Overview

The AI Code Reviewer is designed as a hybrid analysis tool. Rather than relying solely on generative models (which can occasionally experience hallucinations or lack static precision), it runs a local deterministic AST/regex validation pass in tandem with an autoregressive Gemini LLM prompt request.

```mermaid
graph TD
    User([User Code]) --> Frontend[React Monaco Workspace]
    Frontend -->|POST /api/review| Backend[FastAPI Server]
    
    subgraph Backend Services
        Backend --> Static[Static / AST Analyzer Module]
        Backend --> AI[AIReviewerService]
    end
    
    subgraph Static Analysis
        Static --> PyAST[Python AST Parser]
        Static --> RegexScanner[C++/Java Block Scanner]
    end
    
    subgraph AI Engine
        AI -->|Gemini Key Check| KeyCheck{Key Set?}
        KeyCheck -->|Yes| Gemini[Gemini API Client]
        KeyCheck -->|No| MockFallback[Mock Generator Heuristics]
    end
    
    PyAST --> Combine[Aggregator]
    RegexScanner --> Combine
    Gemini --> Combine
    MockFallback --> Combine
    
    Combine --> Response[Review Response JSON]
    Response --> Frontend
```

## Architectural Components

### 1. Frontend Client
* **Technology**: React 18 + Vite (for high-speed HMR) + Javascript.
* **Code Editor**: Monaco Editor (`@monaco-editor/react`), supporting code-folding, syntax highlighting, syntax-hint linting, and multiple language scopes.
* **Style System**: Premium custom dark-slate layout containing custom CSS variables, flex/grid layouts, responsiveness settings, status badges, and loading screens.

### 2. Backend Server
* **Technology**: Python 3.10+ + FastAPI + Uvicorn.
* **Endpoints**:
  * `GET /health`: Operational health check reading environment status and checking if the Gemini API Key is configured.
  * `POST /api/review`: Handles request parsing, triggers language-specific code analyzers, calls the LLM, and builds the integrated response payload.

### 3. Code Analyzer Modules
* **Python Analyzer**: Parsed via Python's standard `ast` compiler module.
  * Measures loop nesting levels by walking `ast.For` and `ast.While` nodes.
  * Identifies recursive methods by looking for function identifiers that call themselves inside their block.
  * Emits alerts for code smells like `eval()`, empty exception catches, or missing docstrings.
* **C++ / Java Analyzer**: Operates using lexical pattern regular expressions.
  * Tracks brace scoping `{}` following loops to determine maximum indentation bounds.
  * Matches class/method names and detects self-calls.
  * Flags memory safety issues in C++ (like `strcpy`, `malloc`, or raw `new/delete` usages) and production logging smells in Java (`System.out.println` or raw Thread creation).

### 4. AIReviewerService
* **Generative Core**: Employs the `google-generativeai` client using `gemini-1.5-flash` to process structured, schema-constrained prompts.
* **Mock Fallback Engine**: If no API key is specified (offline developer experience), the service generates mock AI reports. It dynamically adapts its recommendations to the code content, using the metrics and vulnerabilities discovered by the deterministic static analyzer so that mock reviews are context-aware.
