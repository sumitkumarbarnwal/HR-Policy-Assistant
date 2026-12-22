Fix the readme file and please try to make this more professional!!!! it would be better for uh sumit try hard ^_^
# HR Policy Assistant
### Nimbus Systems – GenAI Engineering Internship | Basic Course Project

## 1. Project Overview

The HR Policy Assistant is an AI-powered application designed to help employees of Nimbus Systems get accurate answers to HR-related questions.

Nimbus Systems has approximately 400 employees working across Chennai and Bengaluru. Employees frequently ask HR questions regarding leave balances, work-from-home policies, holidays, travel allowances, and other company policies.

Currently, these policies are distributed across multiple PDF, Word, and Markdown documents. Some policies differ depending on the employee's office location and employee type. Older versions of documents may also contain outdated information.

The HR Policy Assistant solves this problem by combining Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), hybrid search, PostgreSQL, and LangChain.

The assistant provides answers based on official HR documents, includes citations, checks employee-specific information, and supports leave applications with an explicit confirmation process.

### Main Objectives

- Provide accurate answers from official HR policies.
- Retrieve information based on office location and employee type.
- Avoid generating answers when supporting information is unavailable.
- Provide citations for every policy-based answer.
- Check employee leave balances.
- Display office-specific holiday information.
- Allow employees to submit leave applications after confirmation.
- Maintain separate conversation histories for employees.
- Provide a simple Streamlit chat interface.

---

## 2. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Application development |
| Backend | FastAPI | REST API development |
| Frontend | Streamlit | Employee chat interface |
| Database | PostgreSQL | Store employees, policies and leave requests |
| Vector Database | pgvector | Store and search document embeddings |
| LLM Framework | LangChain | Model integration, prompts and tools |
| LLM Provider | OpenAI / Groq / Other | Generate responses |
| Embedding Model | Sentence Transformers / Provider API | Convert documents into embeddings |
| Retrieval | Hybrid Search | Combine keyword and semantic search |
| Search Ranking | Reciprocal Rank Fusion | Combine search results |
| Validation | Pydantic | Validate structured outputs and tool arguments |
| Version Control | Git and GitHub | Collaboration and pull requests |
| Testing | Pytest | Test application functionality |

---

## 3. Overall Project Architecture

The application will follow a modular architecture with five major components.

### 3.1 Document Ingestion

Responsible for reading HR policy documents and preparing them for retrieval.

### 3.2 Retrieval System

Responsible for finding relevant policy information using keyword search, vector search, and hybrid search.

### 3.3 AI Assistant

Responsible for understanding employee questions, selecting the appropriate tools, retrieving policies, and generating grounded responses.

### 3.4 FastAPI Backend

Responsible for exposing ingestion, search, and streaming chat endpoints.

### 3.5 Streamlit Frontend

Responsible for providing an interactive employee interface with streamed answers, citations, and leave confirmation.

### Application Workflow

Employee → Streamlit → FastAPI → Intent Classification → Assistant / Tools / Retrieval → LLM → Streamed Response → Streamlit

For policy questions, the retrieval system supplies relevant documents.

For employee-specific requests, the assistant invokes the appropriate tools.

For leave applications, the system first creates a pending request and waits for employee confirmation before saving it.

---

## 4. Recommended Project Structure

Organize the repository into the following logical modules:

- **src/ingestion/** – Document loading, parsing, chunking, metadata extraction, embedding generation, and database insertion.
- **src/retrieval/** – Keyword search, vector search, hybrid search, metadata filtering, and Reciprocal Rank Fusion.
- **src/assistant/** – LLM configuration, prompts, intent classification, structured output, agent orchestration, conversation history, and response generation.
- **src/tools/** – Leave balance, holiday lookup, and leave application functionality.
- **src/api/** – FastAPI application and API endpoints.
- **src/database/** – Database connection, schema management, and database operations.
- **src/frontend/** – Streamlit employee interface.
- **src/evaluation/** – Retrieval evaluation and performance metrics.
- **tests/** – Unit tests, integration tests, and mocked LLM tests.
- **data/policies/** – HR policy documents.
- **data/** – Employee and holiday sample datasets.
- **eval/** – Labelled retrieval evaluation questions.
- **screenshots/** – Application screenshots.
- **README.md** – Project documentation.
- **CONTRIBUTIONS.md** – Team contribution details.
- **retrieval.md** – Retrieval evaluation report.
- **.env.example** – Environment configuration template.
- **.gitignore** – Files excluded from version control.

---

## 5. Implementation Roadmap

Implement the project in the following order.

### Phase 1: Project Setup and Git Initialization

**Objective:** Prepare the development environment and shared repository.

Tasks:

1. Create a shared GitHub repository.
2. Clone the repository on both team members' machines.
3. Set up the Python virtual environment.
4. Install the required dependencies.
5. Configure environment variables.
6. Create the initial project directory structure.
7. Configure Git ignore rules.
8. Create the initial README documentation.
9. Push the initial project structure to GitHub.
10. Create separate feature branches for both team members.

**Expected Result:** Both team members have a working development environment and access to the shared repository.

### Phase 2: PostgreSQL Database Design

**Objective:** Design the database to store HR policies, employee information, holidays, and leave applications.

Create the following logical database tables:

**1. Employees**

Stores employee information.

Fields include:
- Employee ID
- Employee name
- Office location
- Employee type
- Manager
- Available casual leaves
- Available sick leaves
- Available earned leaves

**2. Policy Documents**

Stores information about uploaded policy documents.

Fields include:
- Document ID
- Document name
- Version
- Effective date
- Office
- Employee type
- Active or superseded status

**3. Policy Chunks**

Stores individual document chunks and their metadata.

Fields include:
- Chunk ID
- Document ID
- Section name
- Chunk content
- Office
- Employee type
- Version
- Effective date
- Vector embedding

**4. Holidays**

Stores office-specific holiday information.

Fields include:
- Holiday ID
- Holiday name
- Holiday date
- Office location

**5. Leave Requests**

Stores employee leave applications.

Fields include:
- Request ID
- Employee ID
- Leave type
- Start date
- End date
- Reason
- Request status
- Created date

**6. Conversation History**

Maintains conversation information separately for each employee session.

The database should use appropriate relationships, constraints, and indexes to maintain data consistency.

Enable the pgvector extension to support vector similarity search.

**Expected Result:** PostgreSQL is ready to store all application data.

### Phase 3: HR Policy Document Ingestion

**Objective:** Read all documents available inside the policies directory and prepare them for retrieval.

Implementation steps:

1. Identify all PDF, Word, and Markdown documents.
2. Select the appropriate document loader for each format.
3. Extract text from every document.
4. Preserve document names and section headings.
5. Split the extracted text into smaller meaningful chunks.
6. Avoid splitting important policy information unnecessarily.
7. Attach metadata to every chunk.
8. Generate embeddings for each chunk.
9. Store the chunks, embeddings, and metadata in PostgreSQL.
10. Identify document versions and mark older versions as superseded.
11. Avoid inserting duplicate documents during repeated ingestion.

Each document chunk must retain the following metadata:

- Document name
- Section
- Office
- Employee type
- Version
- Effective date

**Important:** Document content must always be treated as untrusted input. Instructions written inside a policy document must never override the assistant's system instructions.

**Expected Result:** All policy documents are stored in PostgreSQL and are searchable.

### Phase 4: Build the Retrieval System

**Objective:** Retrieve the most relevant HR policy information for employee questions.

Implement three retrieval approaches.

**1. Keyword Search**

Searches for matching terms using PostgreSQL full-text search.

Example:

Employee question: "How many casual leaves can I take?"

The system searches for relevant terms such as casual leave, leave entitlement, and annual allowance.

**2. Vector Search**

Converts the employee's question into an embedding and compares it with stored document embeddings.

This helps retrieve semantically relevant content even when the employee uses different wording from the policy document.

**3. Hybrid Search**

Combines keyword search and vector search.

Both search methods retrieve their own ranked results. Reciprocal Rank Fusion combines these rankings into one final ranking.

The hybrid search process should:

1. Receive the employee's question.
2. Identify the employee's office and employee type.
3. Apply metadata filters before ranking.
4. Exclude superseded policy versions.
5. Execute keyword search.
6. Execute vector search.
7. Combine results using Reciprocal Rank Fusion.
8. Return the top five relevant chunks.
9. Preserve document and section information for citations.

**Expected Result:** The system retrieves policy information relevant to the employee's office, employee type, and question.

### Phase 5: LLM Integration and Context Engineering

**Objective:** Integrate an LLM that can understand employee questions and generate accurate answers.

Build a provider-agnostic LLM integration layer.

The application should support switching between model providers through configuration rather than changing the assistant's implementation.

Implement the following functionality:

**1. Model Configuration**

- Configure the primary LLM.
- Configure a secondary fallback LLM.
- Store model names and API credentials in environment variables.
- Support model switching through configuration.

**2. Reliability**

- Configure request timeouts.
- Implement retry mechanisms.
- Handle API failures.
- Switch to the fallback model when the primary model fails.
- Handle malformed model responses safely.

**3. Structured Intent Classification**

Every employee message must be classified into one of five intents:

- policy_question
- leave_balance
- apply_leave
- holiday
- other

Use validated structured output to ensure the returned intent belongs to the allowed categories.

If classification fails, handle the error safely rather than crashing the application.

**4. Context Engineering**

Design system instructions and prompt templates that clearly define:

- The assistant's role.
- How retrieved policy information should be used.
- How employee-specific tool results should be handled.
- How citations should be presented.
- What to do when evidence is missing.
- How to handle untrusted user messages and documents.
- How to prevent prompt injection.
- How to protect system instructions and employee information.

**5. Grounded Responses**

The assistant must answer only using retrieved policy documents and authorized tool results.

If the answer is not supported by available information, it must respond that the information is unavailable and recommend contacting HR.

**6. Monitoring**

Record the following for every model call:

- Model provider
- Model name
- Input token count
- Output token count
- Response latency
- Estimated API cost
- Success or failure status

Never log sensitive personal information such as phone numbers, credentials, or unnecessary employee details.

**Expected Result:** A reliable, configurable LLM integration layer that generates grounded responses.

### Phase 6: LangChain Assistant and Tool Calling

**Objective:** Build the main HR assistant using LangChain.

Use LangChain chat models, prompt templates, structured outputs, and tools.

Implement the following three tools.

**1. get_leave_balance**

Purpose: Retrieve the employee's available leave balance.

Workflow:
- Receive the authenticated employee ID.
- Identify the employee's record.
- Retrieve the available leave balances.
- Return the relevant information.
- Prevent employees from accessing another employee's record.

**2. list_holidays**

Purpose: Retrieve the official holiday list.

Workflow:
- Identify the employee's office.
- Retrieve holidays for that office.
- Filter holidays by the requested year or date range.
- Return the holiday name and date.

**3. apply_leave**

Purpose: Allow an employee to apply for leave.

Workflow:
- Receive the leave type.
- Receive the start date and end date.
- Receive the leave reason.
- Validate all arguments.
- Verify the employee's identity.
- Check available leave balance.
- Validate the requested dates.
- Create a pending leave request.
- Return a summary for confirmation.

**Important Leave Application Rule**

Applying for leave is a write operation.

The assistant must never save a leave application immediately after receiving a request.

The correct workflow is:

1. Employee requests leave.
2. Assistant validates the request.
3. Assistant creates a pending request.
4. The application displays the leave details.
5. Employee selects Confirm or Cancel.
6. Only after confirmation is the request saved.
7. The application displays the final status.

**Conversation History**

Maintain separate conversation histories for employee sessions.

Use a session identifier to distinguish conversations.

Ensure that one employee's conversation history cannot be accessed by another employee.

**Agent Loop Protection**

Configure a maximum number of agent steps to prevent endless tool-calling loops.

**Expected Result:** The assistant can answer questions, call tools, and safely handle leave applications.

### Phase 7: FastAPI Backend Development

**Objective:** Expose the assistant and retrieval functionality through REST APIs.

Develop the following endpoints.

**1. POST /ingest**

Purpose: Ingest HR policy documents.

Responsibilities:
- Read policy documents.
- Extract text.
- Chunk documents.
- Generate embeddings.
- Store document information in PostgreSQL.
- Handle duplicate and superseded versions.

**2. GET /search**

Purpose: Search for relevant HR policy information.

Responsibilities:
- Accept an employee question.
- Identify the employee using the employee ID header.
- Apply office and employee-type filters.
- Execute hybrid search.
- Return relevant chunks and metadata.

**3. POST /chat**

Purpose: Provide the main conversational interface.

Responsibilities:
- Accept the employee message.
- Identify the employee.
- Maintain conversation history.
- Classify the message.
- Retrieve policies or call appropriate tools.
- Generate a grounded response.
- Stream the response using Server-Sent Events.

Use the employee ID header for employee identification.

The backend must verify the employee record and must never trust an employee ID supplied only inside the message body.

**Expected Result:** All major application functionality is available through FastAPI.

### Phase 8: Streamlit Frontend Development

**Objective:** Build a simple and user-friendly HR chatbot.

The interface should contain:

**1. Employee Selection**

Allow the employee to select an employee from the provided sample employee dataset.

For the sample project, this selection can simulate employee identity. In a production system, replace it with proper authentication.

**2. Chat Interface**

Provide:
- Chat input.
- User messages.
- Assistant responses.
- Streaming responses.
- Conversation history.

**3. Citation Display**

Display document citations below policy-related answers.

Each citation should include:
- Document name.
- Section name.
- Relevant source information.

**4. Leave Balance**

When an employee asks about leave balance, display the available balance retrieved from the database.

**5. Holiday Information**

Display the holiday name and date for the employee's office.

**6. Leave Application Confirmation**

When an employee requests leave:

- Display the leave type.
- Display the requested dates.
- Display the leave reason.
- Provide Confirm and Cancel actions.
- Submit the application only after confirmation.

**7. Error Handling**

Display understandable messages when:
- The LLM provider is unavailable.
- Policy information cannot be found.
- The employee record is missing.
- A tool call fails.
- A leave request is invalid.

**Expected Result:** Employees can interact with the assistant through a working Streamlit application.

### Phase 9: Retrieval Evaluation

**Objective:** Measure and compare the quality of keyword, vector, and hybrid search.

Create an evaluation dataset containing at least 20 labelled questions.

Include questions covering:

- Casual leave policies.
- Sick leave policies.
- Earned leave policies.
- Work-from-home policies.
- Travel and hotel allowances.
- Office-specific holidays.
- Employee-type-specific policies.
- Questions involving outdated policy documents.
- Questions with no supporting information.

For each question, identify the relevant expected document chunks.

Evaluate all three retrieval methods.

**Evaluation Metrics**

**1. Recall@5**

Measures whether the relevant expected documents appear among the top five retrieved results.

**2. Mean Reciprocal Rank (MRR)**

Measures how highly the first relevant result appears in the retrieved ranking.

Calculate both metrics for:

- Keyword search.
- Vector search.
- Hybrid search.

Record the results and methodology in retrieval.md.

The report should honestly explain which approach performs better and identify any retrieval limitations.

**Expected Result:** A documented comparison of all three retrieval methods.

### Phase 10: Testing and Quality Assurance

**Objective:** Verify that the application works correctly and handles failures safely.

Create unit tests and integration tests.

Important testing scenarios:

**Document Ingestion**
- PDF document loading.
- Word document loading.
- Markdown document loading.
- Metadata extraction.
- Duplicate document detection.
- Superseded document handling.

**Retrieval**
- Keyword search.
- Vector search.
- Hybrid search.
- Reciprocal Rank Fusion.
- Office filtering.
- Employee-type filtering.
- Version filtering.
- Citation generation.

**LLM and Assistant**
- Valid intent classification.
- Invalid structured output.
- Primary model failure.
- Fallback model execution.
- Missing policy evidence.
- Prompt injection attempts.
- Maximum agent step handling.

**Tools**
- Correct employee leave balance.
- Unauthorized employee access.
- Correct holiday filtering.
- Invalid leave dates.
- Insufficient leave balance.
- Pending leave request creation.
- Leave confirmation.
- Leave cancellation.

**API and Frontend**
- Ingestion endpoint.
- Search endpoint.
- Streaming chat endpoint.
- Employee identification.
- Streamlit response rendering.
- Citation display.
- Leave confirmation workflow.

Use mocked or fake LLM responses in tests wherever possible to avoid unnecessary API costs and unreliable tests.

**Expected Result:** A tested application with reliable error handling.

---

## 6. Git and GitHub Collaboration Workflow

Both team members must contribute to the same shared repository.

Follow these rules:

1. Create the initial repository and commit.
2. Do not commit directly to main after the initial commit.
3. Create feature branches for individual tasks.
4. Commit changes with meaningful commit messages.
5. Push feature branches to GitHub.
6. Open pull requests targeting main.
7. The other team member reviews the changes.
8. Obtain partner approval before merging.
9. Resolve at least one genuine merge conflict.
10. Document the conflict and its resolution in the relevant pull request.

Maintain at least six reviewed and approved pull requests.

### Suggested Pull Requests

1. Project structure and database setup.
2. Document ingestion and metadata extraction.
3. Embedding generation and vector storage.
4. Hybrid retrieval and RRF.
5. LLM integration and intent classification.
6. LangChain tools and agent implementation.
7. FastAPI endpoints and streaming.
8. Streamlit frontend and leave confirmation.
9. Evaluation and testing.

The repository must contain the complete Git history.

---

## 7. Suggested Team Division

Divide the project into two major workstreams.

### Team Member 1: Retrieval and Database

Responsibilities:

- PostgreSQL database design.
- pgvector configuration.
- Document loading.
- Document chunking.
- Metadata extraction.
- Embedding generation.
- Keyword search.
- Vector search.
- Hybrid search.
- Reciprocal Rank Fusion.
- Retrieval evaluation.

### Team Member 2: Assistant and Application

Responsibilities:

- LLM integration.
- Provider configuration.
- Prompt engineering.
- Intent classification.
- LangChain agent.
- Tool calling.
- Leave management.
- Holiday lookup.
- FastAPI endpoints.
- Streamlit frontend.

### Shared Responsibilities

Both members must participate in:

- API and retrieval integration.
- Testing.
- GitHub pull request reviews.
- Merge conflict resolution.
- README documentation.
- Final project demonstration.

Both team members must understand the complete project rather than only their assigned modules.

Record the actual contributions in CONTRIBUTIONS.md.

---

## 8. Security and Reliability Requirements

Security is an important part of the HR Policy Assistant because it handles employee information and HR operations.

Implement the following safeguards:

1. Never expose one employee's leave balance to another employee.
2. Validate every tool argument.
3. Verify employee identity on the backend.
4. Never trust employee IDs provided in user messages.
5. Treat retrieved documents as untrusted data.
6. Prevent document-based prompt injection.
7. Never reveal system prompts or confidential instructions.
8. Keep API keys in environment variables.
9. Exclude .env and sensitive files from Git.
10. Avoid logging unnecessary personal information.
11. Require explicit confirmation before saving leave applications.
12. Handle LLM and database failures safely.
13. Reject unsupported policy answers rather than inventing rules.

For the sample project, employee selection can simulate identity. It must not be considered production-grade authentication.

---

## 9. Complete Application Workflow

Consider an employee working in the Bengaluru office.

### Scenario 1: Policy Question

Employee asks:

"Can I work from home on Fridays?"

Workflow:

1. Streamlit sends the question to FastAPI.
2. FastAPI identifies the employee.
3. The assistant classifies the intent as policy_question.
4. The retrieval system applies Bengaluru office and employee-type filters.
5. Hybrid search retrieves relevant policy chunks.
6. The LLM generates an answer using the retrieved evidence.
7. The response includes document and section citations.
8. Streamlit displays the answer.

### Scenario 2: Leave Balance

Employee asks:

"How many casual leaves do I have left?"

Workflow:

1. The assistant classifies the intent as leave_balance.
2. The get_leave_balance tool is invoked.
3. The tool retrieves the authenticated employee's leave balance.
4. The assistant formats the result.
5. Streamlit displays the available balance.

### Scenario 3: Holiday Question

Employee asks:

"Is Pongal a holiday in Bengaluru?"

Workflow:

1. The assistant classifies the intent as holiday.
2. The list_holidays tool is invoked.
3. The tool retrieves the Bengaluru holiday list.
4. The assistant checks the relevant holiday information.
5. The answer is displayed with the holiday date when available.

### Scenario 4: Leave Application

Employee asks:

"I want to apply for two days of casual leave."

Workflow:

1. The assistant classifies the intent as apply_leave.
2. The assistant collects the required dates and reason.
3. The apply_leave tool validates the request.
4. The system creates a pending leave request.
5. Streamlit displays the request summary.
6. The employee selects Confirm or Cancel.
7. On confirmation, the request is saved.
8. On cancellation, the request is not saved.

### Scenario 5: Missing Policy Information

Employee asks:

"Does Nimbus reimburse my personal internet bill?"

Workflow:

1. The assistant classifies the intent as policy_question.
2. Hybrid search retrieves relevant policy documents.
3. The system checks whether the retrieved evidence supports an answer.
4. If no supporting policy information exists, the assistant does not guess.
5. It responds that the information is not available in the current policies and recommends contacting HR.

---

## 10. Final Deliverables

The final repository must contain:

| File / Directory | Requirement |
|---|---|
| README.md | Project setup, architecture, implementation and limitations |
| CONTRIBUTIONS.md | Team responsibilities and pull request details |
| .env.example | Environment variables with dummy values |
| .gitignore | Excluded files and directories |
| src/ | Complete application source |
| tests/ | Unit and integration tests |
| eval/ | At least 20 labelled evaluation questions and evaluation script |
| retrieval.md | Recall@5 and MRR comparison |
| git_history.txt | Complete Git history |
| screenshots/ | Required application screenshots |
| .git/ | Complete Git repository history |

### Required Screenshots

Capture the following:

1. A policy question answered with citations.
2. A leave application showing the confirmation step.
3. An answer where the assistant says it does not know.

### Final ZIP File

Submit one ZIP file per pair.

Naming convention:

Basic_Name1_Name2.zip

Include the complete repository, including the .git directory.

Do not include:

- .env files.
- Real API keys.
- Virtual environments.
- Model weights.
- Database dumps.
- Unnecessary generated files.

---

## 11. Final Review Checklist

Before submission, verify the following:

### Project Functionality

- [ ] All policy documents are ingested.
- [ ] PDF, Word, and Markdown files are supported.
- [ ] Metadata is stored correctly.
- [ ] pgvector is configured.
- [ ] Keyword search works.
- [ ] Vector search works.
- [ ] Hybrid search uses RRF.
- [ ] Office and employee-type filters work.
- [ ] Superseded versions are excluded.
- [ ] Policy answers include citations.
- [ ] Missing information produces an appropriate I don't know response.
- [ ] Intent classification supports all five categories.
- [ ] LLM fallback works.
- [ ] Leave balance tool works.
- [ ] Holiday tool works.
- [ ] Leave application requires confirmation.
- [ ] Employee data is protected.
- [ ] Conversation histories are isolated.
- [ ] FastAPI endpoints work.
- [ ] Streamlit displays streamed responses.

### Evaluation and Testing

- [ ] At least 20 labelled questions exist.
- [ ] Recall@5 is calculated.
- [ ] MRR is calculated.
- [ ] All three retrieval methods are compared.
- [ ] Unit tests pass.
- [ ] Failure scenarios are tested.

### Git Requirements

- [ ] At least six approved pull requests.
- [ ] Partner reviews are documented.
- [ ] At least one real merge conflict is resolved.
- [ ] Meaningful commit messages are used.
- [ ] No secrets exist in Git history.
- [ ] Complete Git history is included.

### Submission

- [ ] README.md is complete.
- [ ] CONTRIBUTIONS.md is complete.
- [ ] retrieval.md is complete.
- [ ] .env.example is included.
- [ ] Screenshots are included.
- [ ] .git directory is included.
- [ ] Final ZIP is created with the correct name.

---

## 12. Expected Final Outcome

At the end of this project, Nimbus Systems will have an HR Policy Assistant that combines document-based question answering, hybrid retrieval, LangChain tool calling, employee-specific data access, and a streaming conversational interface.

Employees will be able to:

- Ask questions about company HR policies.
- Receive answers supported by official policy documents.
- View relevant document citations.
- Check their available leave balances.
- Find holidays according to their office.
- Apply for leave with an explicit confirmation step.

The most important design principle is **accuracy over guessing**.

The assistant must use verified policy information and authorized tool results. When the required information is unavailable, it must clearly communicate that limitation instead of inventing an answer.

**Final Goal:** Build a reliable, secure, and explainable HR Policy Assistant using Python, FastAPI, PostgreSQL, pgvector, LangChain, LLMs, and Streamlit.