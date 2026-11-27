# PRD modes and examples

## Select the level of detail

| User request | Appropriate result | Avoid |
| --- | --- | --- |
| “Short architecture and user stories for AI design” | Component/technology table, material constraints, outcome-oriented story list, open decisions | Endpoint catalogs, schema dumps, acceptance matrices, tool setup invented from examples |
| “Client proposal plus internal design notes” | Client problem/solution/deliverables and a separate compact technical section | CMS/API jargon in the client narrative; two copies of the same requirements |
| “Review against AI-spec best practices” | Evidence-based fit/gaps, scoped corrections, design-readiness versus coding-readiness | Treating every missing coding detail as a defect in an early design brief |
| “Implementation-ready feature spec with proof” | Relevant feature-spec and proof workflow, linked to the shared PRD | Claiming natural-language scenarios are executable evidence |
| “Remove acceptance criteria” | Preserve story outcomes and technical constraints while removing the criteria | Reintroducing them under another heading or changing requirement strength |

## Compact design-brief example

The example below illustrates structure, not required technologies or a proposed product scope.

**Outcome:** Give members a personal document archive and staff a trace of document-access activity. Start with one document category.

| Component | Responsibility | Technology or decision |
| --- | --- | --- |
| Member portal | Personal login and document consultation | Reuse the existing web platform |
| Administration | Authorized staff manage member accounts | Existing administration interface |
| Application services | Authorization, document ownership and catalog | Module within the current application proposed |
| Document repository | Store and retrieve files by stable provider IDs | Managed repository; provider to confirm |
| Automation | Receive notifications, transfer files, retry failed work | Existing automation engine preferred |

**Design constraints:** The application authorizes each read. A stable member ID owns the archive; email is a routing attribute. Retried transfers must not duplicate completed work. An ambiguous recipient must not publish a document to a guessed account. These constraints are useful because they change identity, publication and recovery design.

**US01:** As an authorized staff member, I want to add a member account through the web portal, so that the member can access their personal archive.

**US02:** As a member, I want to consult and download my documents in one place, so that I can retrieve them when needed.

**Open decisions:** Verify sample incoming messages and available recipient metadata. Confirm repository access and the policy for inactive members. Versions, endpoints and deployment commands are not yet chosen.

## Separate product intent from implementation

Weak story: “As a developer, I want a table and an HTTP endpoint so that the system is robust.” This is a task dressed as a user need.

Better story: “As an authorized staff member, I want to suspend and reactivate a member's access without losing their archive, so that I can manage membership changes.”

Useful technical driver: “Authentication stays with the existing identity subsystem. Disabling access preserves the stable member and repository identifiers.”

Leave the route name, database columns and event transport to the design unless they are established contracts. If the user does ask for acceptance criteria, describe starting conditions, actor action and observable result, including relevant failure and permission behavior. Keep criteria separate from the high-level story.

## Judge readiness precisely

A design brief can be useful before a repository or provider account exists. It should state what is confirmed and which uncertainties affect the design. For implementation, inspect the environment and resolve the contracts actually needed for the first vertical outcome.

Check the six coding-context areas from the method reference only at the relevant stage: commands, tests, source structure, code style, Git workflow and execution boundaries. Reuse existing project guidance. Do not create placeholders for all six merely to make an early PRD look complete.

For work on one story, provide that story, the relevant architecture and the applicable constraints. Update the source brief when decisions change rather than duplicating it across prompts and plans.
