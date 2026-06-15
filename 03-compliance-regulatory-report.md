# Compliance & Regulatory Report: FamFin — Family Finance Manager

## Executive Summary
FamFin is a self-hosted, local-only family finance manager for 2 users (Olawole
and spouse) in Lagos, Nigeria. The app qualifies for the "personal or household
purposes" exemption under Section 3(1) of the Nigeria Data Protection Act (NDPA)
2023, which exempts it from most NDPA obligations including registration with
the NDPC. However, security best practices and the Cybercrimes Act 2015 still
apply. This report documents all applicable requirements.

## Applicable Regulations
| Regulation | Jurisdiction | Applies To | Key Requirements |
|------------|-------------|------------|-----------------|
| NDPA 2023 | Nigeria | Personal data processing | Personal/household exemption likely applies |
| NDPR 2019 | Nigeria | Superseded by NDPA | Informational reference only |
| Cybercrimes Act 2015 | Nigeria | All computer systems | Criminalizes unauthorized access, data interference |
| CBN Cybersecurity Framework | Nigeria | Financial data (best practice) | Security controls, incident response |
| GAID 2025 | Nigeria | NDPA implementation | DPIA requirements, data subject rights |

## Regulatory Bodies
| Body | Region | Role | Compliance Actions Needed |
|------|--------|------|--------------------------|
| NDPC (Nigeria Data Protection Commission) | Nigeria | Data protection oversight | Likely exempt; no registration needed |
| NITDA | Nigeria | Technology regulation | No action for personal use |
| CBN | Nigeria | Financial regulation | Not a financial institution; best practice only |
| FIRS | Nigeria | Tax authority | 6-year record retention recommended |

## Personal Data Classification
| Data Type | Sensitivity | Storage Requirements | Handling Rules |
|-----------|-------------|---------------------|----------------|
| User names, emails | Internal | Encrypted at rest | Access controlled |
| Income/expense amounts | Confidential | Encrypted at rest | Access controlled |
| Receipt images | Confidential | Encrypted at rest, local only | Delete after 1-2 years |
| Grocery purchase history | Internal | Encrypted at rest | Anonymize for AI processing |
| Telegram IDs | Internal | Encrypted at rest | Link to user accounts |
| Spending patterns | Confidential | Encrypted at rest | Never shared externally |

## Key Finding: Personal/Household Exemption
Section 3(1) of NDPA 2023 exempts processing "by a natural person in the course
of a purely personal or household activity." Since FamFin is used by Olawole and
spouse (same household) for personal finance management with no external users or
commercial purpose, this exemption likely applies. This means:
- NO registration with NDPC required
- NO DPIA required (but recommended as best practice)
- NO 72-hour breach notification to NDPC
- NO DPO appointment required
- Data subject rights still apply between the two users

## Consent Requirements
- Both users consent to their own data processing by using the app
- Consent acknowledgment in app UI recommended
- Spouse has right to access, edit, and delete their own data
- Consent can be withdrawn (user can delete their account/data)

## Data Subject Rights (Between Users)
| Right | Implementation |
|-------|---------------|
| Right of access | Export data as CSV/JSON |
| Right to rectification | Edit transactions in app |
| Right to erasure | Delete transactions or wipe account |
| Right to portability | Export in standard format |
| Right to object | Stop specific processing |

## Data Retention
| Data Type | Retention Period | Reason |
|-----------|-----------------|--------|
| Active transactions | Indefinite | While app is in use |
| Archived transactions | 6 years | FIRS tax compliance |
| Receipt images | 1-2 years | After OCR extraction |
| Price history | Indefinite | For trend analysis |
| Deleted data | 30 days | Soft delete before permanent |

## Security Requirements

### Data at Rest
- SQLite with SQLCipher encryption (AES-256)
- Full-disk encryption on host machine (LUKS)
- Encrypted receipt image storage
- Strong password/PIN for app access

### Data in Transit
- HTTPS/TLS for web dashboard (self-signed cert OK for local)
- Telegram Bot API uses HTTPS by default
- No external API calls (all AI local via Ollama)

### Access Control
- JWT-based authentication
- Separate user accounts (Olawole + spouse)
- Session timeout after 30 minutes
- Role-based access (admin vs user)

### Backup
- Daily automated backup of SQLite database
- Weekly backup of receipt images
- Encrypted backup files
- Test restoration quarterly

### System Security
- OS and software updates
- Firewall enabled
- No unnecessary services
- Physical machine security

## Telegram Data Handling
- Telegram messages (including receipt images) transit through Telegram's
  servers (outside Nigeria)
- Mitigation: Delete Telegram messages after processing receipt
- Receipt images stored locally only after extraction
- No financial data sent to Telegram (only received from)
- Consider: Telegram Bot API self-hosted server for full data sovereignty

## Compliance Checklist (Implementation)
- [ ] SQLite encryption (SQLCipher) enabled
- [ ] Full-disk encryption on host
- [ ] JWT authentication with bcrypt password hashing
- [ ] Session timeout (30 min)
- [ ] Consent acknowledgment in app UI
- [ ] Data export functionality (CSV/JSON)
- [ ] Data deletion functionality
- [ ] Automated daily backups (encrypted)
- [ ] Receipt image auto-cleanup after 1-2 years
- [ ] Firewall enabled on host
- [ ] No external API calls (verify no telemetry)
- [ ] Privacy notice displayed in app
- [ ] User rights implementation (access, edit, delete, export)
- [ ] Audit log for data access
- [ ] 6-year retention policy for financial records

## Penalties for Non-Compliance
If exemption is lost (e.g., app is shared beyond household):
- NDPA fines: Up to ₦2,000,000 or 2% of annual revenue
- Cybercrimes Act: Up to ₦10,000,000 and/or 5 years imprisonment for
  unauthorized access
- Note: For a 2-user personal app, risk of enforcement is extremely low
