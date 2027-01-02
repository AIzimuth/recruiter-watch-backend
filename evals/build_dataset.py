"""Fictional resumes with hand-written labels. Run to regenerate dataset.json."""
import json
from pathlib import Path

J, M, S = "Junior", "Middle", "Senior"
CASES = [
 ("plain-frontend", M, "React, TypeScript, Redux, Jest, CSS", "Frontend developer, 3 years of experience.\nBuilt a booking interface in React and TypeScript, state in Redux, unit tests in Jest. Wrote responsive CSS for mobile."),
 ("java-not-js", S, "Java, Spring, PostgreSQL, Kafka, Docker", "Senior backend engineer, 8 years.\nDesigned payment services in Java and Spring, PostgreSQL storage, events through Kafka. Everything ships in Docker."),
 ("js-not-java", M, "JavaScript, Vue, Node.js, MongoDB", "Web developer with 4 years in product teams.\nJavaScript on both sides: Vue in the browser, NodeJS and Mongo on the server."),
 ("negation", M, "Python, Django, PostgreSQL", "Backend developer, 3 years.\nPython and Django services on Postgres. I have not worked with Kubernetes or AWS: a separate team handled the infrastructure."),
 ("wants-to-learn", J, "HTML, CSS, JavaScript", "Junior web developer, 8 months of internship.\nLanding pages with HTML, CSS and JavaScript. Next I would like to learn React and TypeScript."),
 ("go-as-verb", M, "PHP, Laravel, MySQL", "Developer, 4 years.\nPHP and Laravel shops on MySQL. I go to clients myself and go through requirements with them."),
 ("go-language", S, "Go, gRPC, Kubernetes, Redis", "Staff engineer, 10 years in infrastructure.\nWrote high-load services in Golang with gRPC, deployed to K8s, cached in Redis. Mentored five engineers."),
 ("spring-season", J, "Python, SQL", "Graduate, spring 2025.\nUniversity projects in Python, reports in SQL. Looking for a first job."),
 ("swift-word", M, "JavaScript, React, GraphQL", "Frontend engineer, 3 years.\nSwift delivery is my strength: shipped a React and GraphQL storefront in JS in six weeks."),
 ("ios", S, "Swift, SwiftUI, CI/CD", "Lead iOS developer, 9 years.\nBanking app in Swift, moved screens to SwiftUI, set up CI/CD and release process for a team of six."),
 ("cpp-csharp", S, "C++, C#, Linux", "Senior developer, 11 years.\nTrading core in C++ on Linux, internal tools in C#."),
 ("dotnet", M, "C#, .NET, Azure, SQL Server", ".NET developer, 4 years.\nASP.NET APIs in C#, hosted on Azure, MS SQL Server underneath."),
 ("manager-of-tech", S, "Jira, SQL", "Engineering manager, 12 years in IT.\nRan a team that built React and Java products; I did not write the code. My own tools are Jira and SQL for reporting."),
 ("data", M, "Python, Pandas, SQL, Airflow", "Data engineer, 3.5 years.\nPipelines in Python and pandas, scheduled by Airflow, marts in SQL."),
 ("ml", S, "Python, PyTorch, Docker, AWS", "Machine learning engineer, 7 years.\nTrained ranking models in PyTorch, Python services in Docker on Amazon Web Services."),
 ("qa", M, "Playwright, TypeScript, CI/CD, Postman", "QA automation engineer, 3 years.\nEnd-to-end suites in Playwright and TypeScript, run on every pull request in our CI/CD. API checks in Postman."),
 ("devops", S, "Terraform, AWS, Kubernetes, Linux, Python", "DevOps lead, 8 years.\nAWS described in Terraform, clusters on Kubernetes, Linux hosts. Automation scripts in Python."),
 ("career-change", J, "HTML, CSS, JavaScript, React", "Ten years as a restaurant manager, now a junior developer.\nFinished a six-month course. Pet projects in HTML, CSS, JavaScript and React."),
 ("express-verb", J, "Python, Flask, SQLite", "Junior developer, 1 year.\nFlask app in Python with SQLite. I express ideas clearly and react calmly to criticism."),
 ("express-framework", M, "Node.js, Express, TypeScript, PostgreSQL", "Backend developer, 3 years.\nREST services on Node.js and Express in TypeScript with PostgreSQL."),
 ("abandoned", M, "Kotlin, Android", "Android developer, 4 years.\nKotlin apps for Android. Tried Flutter for one evening and never used it at work."),
 ("nextjs", S, "Next.js, React, TypeScript, Tailwind CSS, GraphQL", "Senior frontend developer, 7 years.\nMoved a marketplace to NextJS, React and TS, styling in Tailwind, data over GraphQL."),
 ("no-title-senior", S, "Ruby, Ruby on Rails, PostgreSQL, Redis", "Developer since 2014, twelve years of commercial work.\nOwned the architecture of a Rails monolith in Ruby, PostgreSQL and Redis, led its split into services."),
 ("sparse", J, "Git, HTML", "Student. No commercial experience.\nI know Git and basic HTML."),
]

# Written after the rules were finished. Do not tune the rules or the prompt on these.
HOLDOUT = [
 ("h-svelte", M, "Svelte, TypeScript, Vite", "Product-minded frontend dev, 4 yrs. Dashboards in Svelte + TypeScript, bundled with Vite."),
 ("h-elixir", S, "Elixir, Phoenix, PostgreSQL", "I have been building telecom backends since 2013. Elixir and Phoenix, Postgres for storage. Led hiring and architecture reviews."),
 ("h-zero-exposure", M, "Java, Spring, Oracle", "Java/Spring developer, five years in banking, Oracle databases. Zero exposure to Docker so far."),
 ("h-colleagues", J, "Python, Selenium", "First year in testing. Autotests in Python and Selenium. Colleagues maintain the Jenkins and Terraform side."),
 ("h-curious", M, "Ruby, Ruby on Rails, Redis", "Rails engineer (Ruby, Redis), 4 years. Curious about Rust, have only read the book."),
 ("h-snowflake", M, "Snowflake, dbt, SQL, Python", "Analytics engineer, 3 years: Snowflake, dbt, plenty of SQL, some Python."),
 ("h-past", S, "C, C++, Embedded Linux", "Firmware for medical devices, 14 years. C and C++, embedded Linux. Set technical direction for two teams."),
 ("h-recruiter", J, "Excel", "HR assistant for 1 year. I screened Kotlin and Swift candidates and kept the pipeline in Excel."),
 ("h-unity", M, "Unity, C#, Git", "Game programmer. Three released titles on Unity with C#, Git for versioning, 4 years in studios."),
 ("h-dropped", M, "React, JavaScript, Cypress", "Frontend, 3 years. React with JavaScript, Cypress tests. We considered Angular and dropped the idea."),
 ("h-student-lead", J, "Java, Git", "Student, lead of the university robotics club. Coursework in Java, Git for group projects."),
 ("h-infra", S, "GCP, Kubernetes, Helm, Prometheus", "Principal SRE, 12 years. GCP, k8s, Helm charts, alerts in Prometheus."),
]

if __name__ == "__main__":
    data = [{"id": i, "text": t, "level": l, "skills": s.split(", "), "split": split}
            for split, cases in (("dev", CASES), ("holdout", HOLDOUT)) for i, l, s, t in cases]
    Path(__file__).with_name("dataset.json").write_text(json.dumps(data, indent=2) + "\n")
    print(len(data), "resumes")
