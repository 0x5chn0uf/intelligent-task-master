---
updated: 2025-07-23
version: "3.0"
scope: [frontend, backend, documentation, git, testing]
designSystem: material-ui-v7
codeStandards: [pep8, typescript-strict, accessibility-first]
---

# 🎨 Development Style Guide

[TOC]

---

## 🎯 Design Philosophy

### Core Principles

- **Security First**: All UI components assume sensitive financial data
- **Accessibility First**: WCAG 2.1 AA compliance by default
- **Performance First**: Sub-2s page loads, optimized for mobile
- **Dark Mode Native**: Primary interface with light mode fallback

### Visual Inspiration

| Platform          | What We Adopt               | How We Improve                 |
| ----------------- | --------------------------- | ------------------------------ |
| **CoinMarketCap** | Portfolio/balance layouts   | Real-time sync indicators      |
| **TradingView**   | Chart patterns & indicators | Cross-protocol DeFi overlays   |
| **DeBankHQ**      | DeFi position displays      | Smart money signal integration |

---

## 🎨 UI/UX Standards

### Design System (Material-UI v7)

```typescript
// Theme structure - use design tokens
const theme = {
  palette: {
    mode: "dark",
    primary: { main: "#00D4AA" }, // Crypto green
    secondary: { main: "#1E1E2E" }, // Deep dark
    error: { main: "#F38BA8" }, // Soft red
    warning: { main: "#FAB387" }, // Warm orange
    success: { main: "#A6E3A1" }, // Soft green
  },
  spacing: 8, // 8px base unit
  typography: {
    fontFamily: '"Inter", "Roboto", sans-serif',
    h1: { fontSize: "2.5rem", fontWeight: 700 },
    body1: { fontSize: "0.875rem" },
  },
};
```

### Component Patterns

- **Financial Data**: Always use monospace fonts with proper decimal alignment
- **Loading States**: Skeleton loading for all financial data (never spinners)
- **Error States**: Graceful degradation with retry mechanisms
- **Empty States**: Actionable guidance (not just "No data found")

### Responsive Breakpoints

```css
/* Mobile-first approach */
mobile: 0-768px      /* Primary target */
tablet: 769-1024px   /* Dashboard condensed */
desktop: 1025px+     /* Full feature set */
```

---

## 💻 Code Style Standards

### Backend (Python/FastAPI)

```python
# File naming: snake_case
# user_profile_usecase.py

# Class naming: PascalCase
class UserProfileUsecase:
    """Handle user profile operations with comprehensive audit logging."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    async def update_profile(
        self,
        user_id: UUID,
        profile_data: UserProfileSchema
    ) -> UserProfile:
        """Update user profile with validation and audit trail."""
        # Always log sensitive operations
        logger.info("profile_update_initiated", user_id=str(user_id))

        # Validate before processing
        if not profile_data.email or len(profile_data.email) > 255:
            raise ValidationError("Invalid email format")

        # Implementation with proper error handling
        try:
            result = await self._repository.update(user_id, profile_data)
            logger.info("profile_update_success", user_id=str(user_id))
            return result
        except Exception as e:
            logger.error("profile_update_failed", user_id=str(user_id), error=str(e))
            raise
```

### Frontend (React/TypeScript)

```typescript
// File naming: PascalCase for components, camelCase for utilities
// UserProfileForm.tsx

interface UserProfileFormProps {
  user: User;
  onSubmit: (data: UserProfileData) => Promise<void>;
  isLoading?: boolean;
}

export const UserProfileForm: FC<UserProfileFormProps> = ({
  user,
  onSubmit,
  isLoading = false,
}) => {
  // Custom hooks first
  const { showNotification } = useNotification();
  const { validateProfile } = useValidation();

  // State management
  const [formData, setFormData] = useState<UserProfileData>({
    email: user.email,
    displayName: user.displayName || "",
  });

  // Event handlers
  const handleSubmit = useCallback(
    async (e: FormEvent) => {
      e.preventDefault();

      try {
        await validateProfile(formData);
        await onSubmit(formData);
        showNotification("Profile updated successfully", "success");
      } catch (error) {
        showNotification("Failed to update profile", "error");
      }
    },
    [formData, onSubmit, validateProfile, showNotification]
  );

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>
        Profile Settings
      </Typography>
      {/* Form implementation */}
    </Paper>
  );
};
```

### API Design Patterns

```python
# RESTful endpoint naming
GET    /api/v1/users/{user_id}/profile
PUT    /api/v1/users/{user_id}/profile
DELETE /api/v1/users/{user_id}/profile

# Response structure (consistent across all endpoints)
{
  "data": { /* actual response */ },
  "meta": {
    "timestamp": "2025-07-23T14:30:00Z",
    "request_id": "req_123456789",
    "version": "v1"
  },
  "errors": [] // Only present if validation errors
}
```

---

## 🧪 Testing Standards

### Test File Organization

```
tests/
├── domains/           # Business logic tests
│   ├── auth/
│   ├── wallets/
│   └── defi/
├── infrastructure/    # Technical tests
│   ├── api/
│   ├── database/
│   └── security/
└── integration/       # End-to-end tests
```

### Test Naming Convention

```python
# Pattern: test_[action]_[scenario]_[expected_result]
def test_update_profile_with_valid_data_returns_updated_user():
    """Test that profile update succeeds with valid input data."""

def test_update_profile_with_invalid_email_raises_validation_error():
    """Test that invalid email triggers proper validation error."""
```

### Coverage Requirements

- **Backend**: 90%+ coverage, 100% for financial calculations
- **Frontend**: 80%+ coverage, 100% for security components
- **Integration**: All critical user flows tested

---

## 📝 Documentation Standards

### File Structure

```markdown
---
title: "API Endpoint Documentation"
author: "Development Team"
date: "2025-07-23"
version: "1.0"
tags: [api, backend, authentication]
---

# Title

[TOC]

## Overview

Brief description with business context.

## Technical Details

Implementation specifics with code examples.

## Examples

Real-world usage scenarios.
```

### Markdown Conventions

- **Headers**: Use sentence case (not Title Case)
- **Code blocks**: Always specify language for syntax highlighting
- **Links**: Use descriptive text (not "click here")
- **Tables**: Include headers and maintain alignment
- **Lists**: Use bullet points for unordered, numbers for sequential steps

---

## 🔧 Git & Development Workflow

### Commit Message Format

```bash
# Format: type(scope): description
feat(auth): add 2FA setup workflow
fix(wallet): resolve balance calculation edge case
docs(api): update authentication endpoint examples
test(defi): add position tracking integration tests

# Breaking changes
feat(api)!: migrate to v2 authentication schema
```

### Branch Naming

```bash
# Feature branches
feature/125-enhanced-security-2fa
feature/126-user-profile-management

# Bug fixes
bugfix/127-wallet-sync-timeout
hotfix/128-critical-auth-bypass

# Documentation
docs/129-api-reference-update
```

### Pull Request Standards

- **Title**: Clear, descriptive summary
- **Description**: Problem + Solution + Testing
- **Checklist**: Tests, docs, security review
- **Labels**: Priority, type, area affected

---

## 🛡️ Security & Accessibility

### Security Guidelines

- **No secrets in code**: Use environment variables
- **Input validation**: Server-side validation for all inputs
- **Audit logging**: Log all sensitive operations
- **Error messages**: Never expose internal details

### Accessibility Standards

```typescript
// Always include proper ARIA labels
<button
  aria-label="Delete portfolio item"
  aria-describedby="delete-help-text"
>
  <DeleteIcon />
</button>

// Semantic HTML structure
<main role="main">
  <section aria-labelledby="portfolio-heading">
    <h2 id="portfolio-heading">Your Portfolio</h2>
  </section>
</main>

// Color contrast: Minimum 4.5:1 ratio
// Keyboard navigation: All interactive elements accessible
// Screen reader: Meaningful text for all content
```

---

## 📊 Performance Standards

### Frontend Metrics

- **First Contentful Paint**: <1.5s
- **Largest Contentful Paint**: <2.5s
- **Time to Interactive**: <3s
- **Bundle Size**: <500KB initial load

### Backend Metrics

- **API Response Time**: <100ms (95th percentile)
- **Database Queries**: <50ms average
- **Memory Usage**: <512MB per container
- **CPU Usage**: <70% under normal load

---

## 🔄 Style Evolution Log

<details>
<summary><strong>Recent Updates (Last 30 days)</strong></summary>

- **2025-07-23**: Added comprehensive code standards and accessibility guidelines
- **2025-07-20**: Material-UI v7 design system integration
- **2025-07-15**: Security-first development principles
- **2025-07-10**: Testing standards and coverage requirements

</details>

---

_This style guide is living documentation - update it as patterns evolve._
