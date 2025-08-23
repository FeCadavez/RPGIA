# Legal Compliance - SRD 5.1 Usage

## Overview

This document outlines the legal compliance of the RPGIA D&D Rules Engine with respect to the D&D 5.1 System Reference Document (SRD) and Wizards of the Coast intellectual property.

## SRD 5.1 License

The D&D 5.1 System Reference Document is licensed under the **Creative Commons Attribution 4.0 International License** (CC-BY 4.0). This means:

- ✅ **You can use, modify, and distribute** SRD content
- ✅ **You must provide attribution** to Wizards of the Coast
- ✅ **You can use for commercial purposes**
- ❌ **You cannot claim ownership** of the SRD content

## What RPGIA Implements (SRD-Safe)

### Core Mechanics
- Ability scores and modifiers (STR, DEX, CON, INT, WIS, CHA)
- Proficiency bonus calculation
- Armor Class (AC) calculation
- Attack rolls and damage
- Saving throws
- Skill checks
- Initiative and turn order
- Conditions and effects

### Equipment
- **Weapons**: All SRD weapons (longsword, dagger, crossbow, etc.)
- **Armor**: All SRD armor types (leather, chain mail, plate, etc.)
- **Properties**: Weapon properties (finesse, versatile, heavy, etc.)

### Game Systems
- Combat mechanics
- Damage types (slashing, piercing, bludgeoning, fire, cold, etc.)
- Resistance, vulnerability, and immunity
- Critical hits and misses
- Cover mechanics
- Range and reach

### Generic Content
- Generic character classes (Fighter, Rogue, Wizard, Cleric)
- Generic races/species (Human, Elf, Dwarf, etc.)
- Generic backgrounds
- Generic spells (mechanics only, no specific spell names)

## What RPGIA Does NOT Include (Protected IP)

### WotC Protected Content
- ❌ **Specific monsters**: Beholder, Mind Flayer, Displacer Beast, etc.
- ❌ **Setting-specific content**: Forgotten Realms, Eberron, etc.
- ❌ **Non-SRD spells**: Specific spell names and descriptions
- ❌ **Non-SRD class features**: Specific subclass abilities
- ❌ **Trademarks**: D&D logos, WotC branding, etc.

### Examples of Forbidden Content
```
❌ FORBIDDEN:
- "Beholder" (monster name)
- "Mind Flayer" (monster name)
- "Fireball" (spell name - not in SRD)
- "Forgotten Realms" (setting name)
- "Dungeons & Dragons" (trademark)
- "Wizards of the Coast" (company name)
```

## Content Policy Implementation

### Aurora Import Filtering
When importing Aurora data, the system includes a content policy switch:

```bash
# Enforce SRD compliance (recommended)
python tools/rpgia_cli.py import-aurora --path "Aurora/" --enforce-srd yes

# Import all content (use with caution)
python tools/rpgia_cli.py import-aurora --path "Aurora/" --enforce-srd no
```

### SRD Filtering Process
1. **Parse Aurora XML files** for character data
2. **Check content against SRD lists** when `--enforce-srd yes`
3. **Filter out non-SRD content** or rename to generic equivalents
4. **Log filtered content** for transparency
5. **Import only SRD-compliant data**

### Generic Equivalents
When non-SRD content is detected, the system may:
- **Skip the content** entirely
- **Rename to generic equivalent** (e.g., "Beholder" → "Eye Tyrant")
- **Use generic mechanics** without specific names

## Attribution Requirements

### Required Attribution
This project includes the following attribution to comply with CC-BY 4.0:

```
This work includes content from the D&D 5.1 System Reference Document 
by Wizards of the Coast, licensed under Creative Commons Attribution 4.0 
International License (CC-BY 4.0).
```

### Where Attribution Appears
- **README.md**: Main project documentation
- **Source code headers**: In relevant modules
- **Generated content**: In output files and logs
- **API responses**: In metadata

## User Responsibility

### Content You Add
- **You are responsible** for any non-SRD content you add
- **Check licensing** before including third-party content
- **Use SRD-compliant names** for custom content
- **Avoid trademarked terms** in your additions

### Examples of Safe Custom Content
```
✅ SAFE:
- "Goblin Chief" (generic monster)
- "Fire Strike" (custom spell name)
- "Mountain Dwarf" (SRD race variant)
- "Soldier" (SRD background)
```

## Compliance Monitoring

### Automated Checks
- **SRD content validation** during import
- **Trademark detection** in user input
- **License compliance** verification
- **Attribution tracking**

### Manual Review
- **Regular audits** of included content
- **Legal review** of new features
- **Community feedback** on compliance
- **Updates** as SRD changes

## Reporting Issues

If you find potential compliance issues:

1. **Check the SRD** first to verify if content is included
2. **Report via GitHub Issues** with specific details
3. **Include source references** when possible
4. **Allow time for review** and correction

## Legal Disclaimer

This document is for informational purposes only and does not constitute legal advice. Users should:

- **Consult legal professionals** for specific legal questions
- **Review current SRD terms** as they may change
- **Verify compliance** for their specific use case
- **Understand their jurisdiction's** intellectual property laws

## Contact Information

For legal compliance questions:
- **GitHub Issues**: Use the "legal" label
- **Email**: [Maintainer contact information]
- **Documentation**: Check this file for updates

## Updates

This document will be updated as:
- **SRD content changes**
- **Legal requirements evolve**
- **New compliance issues** are identified
- **User feedback** suggests improvements

---

**Last Updated**: [Date]
**SRD Version**: 5.1
**License**: Creative Commons Attribution 4.0 International
