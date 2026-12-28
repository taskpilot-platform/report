---
name: hf-deploy-verifier
description: Verify Maven build, Java 25 compatibility, Docker container execution, and Hugging Face deployment safety prior to pushing code to GitHub.
---

# Hugging Face Deployment & Pre-Push Verifier Skill

This skill ensures that code changes are fully validated against Hugging Face Spaces environment requirements before code is allowed to be pushed to GitHub or merged.

## Requirements & Environment Compatibility
1. **Java Version**: Hugging Face Space uses **Java 25** (`eclipse-temurin:25-jdk-alpine` and `eclipse-temurin:25-jre-alpine`). All `pom.xml` properties must specify `<java.version>25</java.version>`.
2. **Lombok Annotation Processor**: Ensure parent `pom.xml` contains explicit `<version>1.18.40</version>` (which supports Java 25 compilation) in `maven-compiler-plugin`'s `annotationProcessorPaths`.
3. **Database Schema & Flyway Auto-Migration Invariant**:
   - Hugging Face Spaces runs in `prod` profile with `spring.jpa.hibernate.ddl-auto: validate`. Hibernate NEVER creates or alters tables in production.
   - Any new or modified JPA `@Entity` column MUST have a corresponding Flyway migration script `V<N>__<description>.sql` under `taskpilot-app/src/main/resources/db/migration/`.
   - `spring-boot-starter-flyway` MUST be declared in `taskpilot-app/pom.xml` (with `<version>4.1.0</version>` in parent `pom.xml`) to ensure `FlywayAutoConfiguration` executes before Hibernate validation.
   - All schema changes MUST pass `EntityFlywaySchemaParityAuditTest` locally prior to pushing.

## Pre-Push Verification Workflow for AI Agents
Any AI Agent working on this codebase MUST run the local verification workflow before initiating a git push:

1. **Run Verification Script**:
   Execute the verification script to compile the codebase, run unit tests, build the Docker image, and run a runtime container smoke test:
   ```bash
   bash taskpilot/scripts/verify-hf-deploy.sh
   ```

2. **Verify Output**:
   Ensure the script outputs `=== Verification PASSED! Safe to push to GitHub & deploy to Hugging Face ===`. If the verification script exits with a non-zero code, resolve the build or runtime issues before proceeding.

3. **GitHub Actions Workflow**:
   The workflow `.github/workflows/deploy-hf.yml` tests both `mvn clean test` and `docker build -t taskpilot-hf-test .` on Java 25 before syncing to the Hugging Face Space.
