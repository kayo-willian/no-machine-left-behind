# Security policy

NMLB is in development (package version 0.1.0). Security review focuses on the current upstream `main`; historical revisions have no separate maintenance guarantee.

## Reporting a vulnerability

Do not open a public issue containing vulnerability details, exploit material, credentials or private machine data. If the repository offers [private vulnerability reporting](https://github.com/kayo-willian/no-machine-left-behind/security), use it. If that option is unavailable, request a private reporting channel from the maintainer without disclosing the details publicly.

Include the affected commit/version, distribution and Python version, a minimal sanitized reproduction, expected and actual behavior, impact and possible mitigation. Use synthetic data wherever possible. Allow the maintainer an opportunity to investigate before public disclosure. No response deadline or bug bounty is promised.

Relevant areas include report parsing and publication, untrusted paths and symlinks, optional subprocess handling, terminal output sanitization, privilege boundaries, privacy and supply-chain risks. NMLB does not require root or automatically install software. Active SMART queries are disabled. Do not test against third-party machines or data without authorization.

## Português do Brasil

O NMLB está em desenvolvimento (versão do pacote 0.1.0); a revisão de segurança prioriza a `main` atual. Revisões antigas não têm garantia de manutenção separada.

Não publique detalhes de vulnerabilidades em issues abertas. Use a [área de segurança do GitHub](https://github.com/kayo-willian/no-machine-left-behind/security) se houver denúncia privada habilitada. Caso contrário, solicite ao mantenedor um canal privado sem revelar detalhes publicamente.

Informe commit/versão, distribuição, versão do Python, reprodução mínima sanitizada, comportamento esperado e observado, impacto e possível mitigação. Use dados sintéticos quando possível. Dê oportunidade de investigação antes da divulgação pública. Não há prazo de resposta ou recompensa garantidos. Áreas relevantes incluem validação e gravação de relatórios, caminhos e links simbólicos não confiáveis, subprocessos opcionais, sanitização do terminal, privilégios, privacidade e cadeia de suprimentos. O NMLB não exige root nem instala software automaticamente; consultas SMART ativas permanecem desativadas. Não teste máquinas ou dados de terceiros sem autorização.
