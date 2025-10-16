# Postgresql Anonymizer masking rules generator

CLI tool to generate [PostgreSQL Anonymizer](https://postgresql-anonymizer.readthedocs.io) 
[masking rules](https://postgresql-anonymizer.readthedocs.io/en/stable/declare_masking_rules/)
with an **anonymize everything by default** approach.

## Idea & concept

Coming from Odoo world, a very modulate business application (an ERP), the data model can evaluate
quickly, adding a related stored field can happens while updating a tiers module easly.

To prevent data leak, it's important to have an **anonymize everything by default** partern
and gives configurable ways to explicitly change or set what should not anonymized or how
to anonymized with defaults configurable values.

> **Note** Comming from odoo, default values are set in the python source code not using
> posgresql default value feature which makes the [Privacy By Default](
> https://postgresql-anonymizer.readthedocs.io/en/stable/privacy_by_default/#caveat-add-a-default-to-the-not-null-columns)
> useless.

While developing this tool I've mainly the [Anonymize an SQL File](https://postgresql-anonymizer.readthedocs.io/en/stable/anonymous_dumps/#anonymizing-an-sql-file) usage in mind so you could get the following flow:

```mermaid
flowchart TD
    subgraph DevPhase["💻 Development Phase"]
        A1[Create custom<br/>anonymization config<br/>YAML/JSON/...]:::file
        A2[Define fields to keep clear<br/>or custom rules]:::config
        A3[Store config in<br/>version control]:::repo
        A1 --> A2 --> A3
    end

    subgraph AnonymizationPhase["🧩 Anonymization Phase"]
        B1[🔌 Connect to<br/>production DB]:::db
        B2[🧾 Dump production<br/>database: SQL file]:::dump
        B3[⚙️ Generate masking rules<br/>using prod DB<br/>+ custom config]:::tool
        B4[🧩 Aggregate SQL dump <br/>+ masking rules<br/>+ optional other SQL<br/>files for data tweaking]:::aggregate
        B5[📦🕵️ Produce anonymized dump<br/>with<br/>PostgreSQL Anonymizer]:::result
        B1 --> B2 & B3 --> B4 --> B5
    end

    DevPhase --> AnonymizationPhase

    classDef db fill:#ffd,stroke:#999,stroke-width:1px;
    classDef dump fill:#ffe5b4,stroke:#999;
    classDef config fill:#b4d8ff,stroke:#666;
    classDef file fill:#c8e6c9,stroke:#666;
    classDef repo fill:#e1bee7,stroke:#666;
    classDef tool fill:#b3e5fc,stroke:#666;
    classDef aggregate fill:#fff9c4,stroke:#666;
    classDef result fill:#dcedc8,stroke:#666;
```

### Development phase

During development, the goal is to *prepare configuration files* describing how each field should be anonymized.

The developer creates a custom config file (.yaml, .json, or .toml), defining exceptions or overrides to the default anonymization behavior.

This file can specify:

 * Which columns/tables should not be anonymized (e.g., functional test references).

 * Which anonymization strategy to apply (random value, hash, nullify, fake name…).

Configs can be split across multiple files, making it easier for different teams or authorities to manage different scopes.

These configs are stored in version control, ensuring reproducibility and traceability.

> 💡 The guiding principle is “anonymize everything by default” and explicitly opt-out for clear fields.

### Anonymization phase

When you need to produce an anonymized version of your production data, the workflow goes as follows:

* Connect to the production database — this ensures you analyze the real schema.
  ⚠️ It’s critical to do it on production (or a fresh restore) to avoid
  missing fields that may not exist in your dev database.

* Dump the production database to an SQL file.
  This dump contains all table structures and data in clear.

* Generate masking rules using the tool.
  The tool connects to the production schema (or its restore) and produces a masking rules file, taking into account the custom config files created earlier.

* Aggregate the dump with the generated masking rules.
  You can also include other SQL scripts if you need to adjust or transform the clear data before anonymization (e.g., fixing inconsistencies, seeding test data).

  ⚠️ Those extra SQL operations occur on clear data before anonymization which happen while dumping data.

* Apply PostgreSQL Anonymizer to process the dump, replacing sensitive values according to the masking rules.

The result is an anonymized SQL dump !

> 🧩 Key principle
> 
> Always generate masking rules from the production schema
> This ensures that no field is forgotten and that your anonymization
> is complete, even if new columns or modules have been added since
> the last anonymization.
 

## Configuration

Configurations can be combined into one file or distributed across multiple files.
Distributing allows overwriting previous configurations,
allowing different authorities to manage them.

Configuration files suported format are those allowed by [dynaconf]()