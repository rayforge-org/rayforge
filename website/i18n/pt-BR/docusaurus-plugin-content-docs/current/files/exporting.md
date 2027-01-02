# Exportando do Rayforge

## Exportar arquivos RD Ruida

Selecione uma máquina Ruida RPA e escolha **Arquivo → Export Ruida RD (Experimental)...**. O arquivo
usa as configurações da máquina selecionada; nenhuma conexão ou envio ao controlador é realizado.

A exportação é experimental e não foi verificada em um controlador. Confira o trabalho e as
configurações da máquina e siga as instruções de segurança do fabricante. A exportação não corrige o
erro “XY Frame over size”.

## Enviar arquivos RD Ruida (experimental)

Conecte uma máquina Ruida RPA diretamente por UDP e desconecte as demais máquinas Ruida. Escolha
**Machine → Upload Ruida RD (Experimental)...**, selecione um arquivo `.rd` local e informe um nome
de controlador não utilizado com 1 a 9 caracteres ASCII imprimíveis. Confira a máquina, o IP, o
estado ocioso do controlador e as proteções contra movimento e emissão aprovadas pelo fabricante.

Para desconectar cada outra máquina, selecione-a e escolha **Machine → Disconnect Ruida...** somente
quando estiver ociosa. Para reconectá-la depois, selecione-a e escolha **Machine → Reconnect
Ruida**.

O recurso não foi verificado em um controlador. Mesmo sem enviar um comando explícito de início, a
máquina pode iniciar inesperadamente ou sobrescrever um arquivo. Um envio iniciado não pode ser
cancelado com segurança e não corrige erros de tamanho do quadro. Verifique o controlador antes de
iniciar manualmente.

Após um envio interrompido ou incerto, o Rayforge bloqueia conexões Ruida. Proteja o laser e
inspecione o controlador, os trabalhos na fila e os arquivos. Somente quando estiver seguro e
ocioso, escolha **Machine → Recover Ruida Upload...** e confirme. Se não for possível desconectar
uma sessão, reinicie o Rayforge. O bloqueio se aplica apenas a processos Rayforge com o mesmo
diretório de configuração, não a outros programas.

Este ambiente de desenvolvimento requer a cópia modificada de `ruida-pa` instalada no Rayforge. As
versões empacotadas ainda não incluem a implementação de envio.

O Rayforge suporta várias opções de exportação para diferentes propósitos:

- **G-code** - Saída de controle da máquina para executar trabalhos
- **HPGL** - Saída vetorial para plotters de caneta e cortadores de arrasto
- **Exportação de Objeto** - Exporta peças de trabalho individuais para formatos vetoriais
- **Exportação de Documento** - Exporta todas as peças de trabalho como um único arquivo

---

## Exportando Objetos

Você pode exportar qualquer peça de trabalho para formatos vetoriais para uso em software de design,
aplicações CAD ou para arquivamento.

### Como Exportar

1. **Selecione uma peça de trabalho** na tela
2. **Escolha Objeto → Exportar Objeto...** (ou clique direito → Exportar Objeto...)
3. **Selecione o formato** e local para salvar

### Formatos Disponíveis

| Formato | Extensão | Descrição                                                                                                            |
| ------- | -------- | -------------------------------------------------------------------------------------------------------------------- |
| **RFS** | `.rfs`   | Formato de esboço paramétrico nativo do Rayforge. Preserva todas as restrições e pode ser reimportado para edição.   |
| **SVG** | `.svg`   | Scalable Vector Graphics. Amplamente compatível com software de design como Inkscape, Illustrator e navegadores web. |
| **DXF** | `.dxf`   | Drawing Exchange Format. Compatível com a maioria das aplicações CAD como AutoCAD, FreeCAD e LibreCAD.               |
| **CDR** | `.cdr`   | Desenho do CorelDRAW. Abre no CorelDRAW e em outros editores vetoriais.                                              |

### Notas de Exportação

- **SVG, DXF e CDR** exportam a geometria resolvida (não restrições paramétricas)
- Exportações usam **unidades em milímetros**
- A geometria é escalada para dimensões reais (espaço do mundo)
- Múltiplos subcaminhos (formas desconectadas) são preservados como elementos separados

### Casos de Uso

**Compartilhando designs:**

- Exporte para SVG para compartilhar com usuários Inkscape
- Exporte para DXF para usuários de software CAD

**Editando posteriormente:**

- Exporte para SVG/DXF/CDR, edite em software externo, reimporte

**Arquivando:**

- Use RFS para designs baseados em esboço para preservar editabilidade
- Use SVG/DXF/CDR para armazenamento de longo prazo ou usuários não-Rayforge

---

## Exportando Documentos

Você pode exportar todas as peças de trabalho em um documento para um único arquivo vetorial. Isso é
útil para compartilhar projetos completos ou criar backups em formatos padrão.

### Como Exportar

1. **Escolha Arquivo → Exportar Documento...**
2. **Selecione o formato** (SVG, DXF ou CDR)
3. **Escolha o local para salvar**

### Formatos Disponíveis

| Formato | Extensão | Descrição                                                                                                            |
| ------- | -------- | -------------------------------------------------------------------------------------------------------------------- |
| **SVG** | `.svg`   | Scalable Vector Graphics. Amplamente compatível com software de design como Inkscape, Illustrator e navegadores web. |
| **DXF** | `.dxf`   | Drawing Exchange Format. Compatível com a maioria das aplicações CAD como AutoCAD, FreeCAD e LibreCAD.               |
| **CDR** | `.cdr`   | Desenho do CorelDRAW. Abre no CorelDRAW e em outros editores vetoriais.                                              |

### Notas de Exportação

- Todas as peças de todos os fluxos de trabalho são combinadas em um único arquivo
- Posições das peças de trabalho são preservadas
- Peças de trabalho vazias são ignoradas
- A caixa delimitadora engloba toda a geometria
- **CDR** grava um desenho do CorelDRAW (versão 12) com a geometria como curvas em uma camada e um
  contorno preto fino

### Casos de Uso

- **Compartilhamento de projeto**: Exporte o projeto inteiro para colaboração
- **Backup**: Crie um arquivo visual do seu trabalho
- **Edição posterior**: Leve o design inteiro para o Inkscape ou software CAD

---

## Exportando G-code

O G-code gerado contém tudo exatamente como seria enviado para a máquina. O formato exato, comandos,
precisão numérica, etc. dependem das configurações da máquina atualmente selecionada e seu dialeto
G-code.

---

### Métodos de Exportação

### Método 1: Menu Arquivo

**Arquivo Exportar G-code** (Ctrl+E)

- Abre diálogo de salvar arquivo
- Escolha local e nome do arquivo
- G-code gerado e salvo

### Método 2: Linha de Comando

```bash
# Exportar via linha de comando (se suportado)
rayforge --export saida.gcode entrada.svg
```

---

### Saída G-code

O G-code gerado contém tudo exatamente como seria enviado para a máquina. O formato exato, comandos,
precisão numérica, etc. dependem das configurações da máquina atualmente selecionada e seu dialeto
G-code.

---

## Exportando HPGL

Para plotters de caneta e cortadores de arrasto que aceitam HPGL, selecione um driver de máquina
**HPGL plotter/cutter** e use **Arquivo → Exportar G-code...** (Ctrl+E). A caixa de diálogo de
salvamento usa `.hpgl` por padrão e também aceita `.plt` e `.hgl`.

O Rayforge emite HPGL vetorial com movimentos absolutos `PA`, estado de caneta modal `PU`/`PD`,
seleção de ferramenta/caneta e comandos opcionais de força/velocidade. A força é configurada por
ferramenta nas configurações do driver HPGL. A velocidade de corte de cada etapa é mapeada para HPGL
`VS` usando a velocidade máxima de corte da máquina e a configuração Maximum VS do driver; a
velocidade de deslocamento não é controlada separadamente. A calibração padrão (velocidade máxima de
corte 1000 mm/min, Maximum VS 10) emite `VS5` para uma etapa de 500 mm/min.

- Ferramenta 0: caneta 1, `FS250`
- Ferramenta 1: caneta 2, `FS350`

Apenas trabalhos vetoriais são suportados; operações de raster/scanline são rejeitadas com erro. O
Rayforge não grava diretamente em `/dev/usb/lp0` ou outros nós de dispositivo e não implementa
limitação de taxa. Envie o arquivo exportado com o fluxo de trabalho normal com controle de fluxo do
seu cortador, por exemplo:

```bash
pv -L 1k job.hpgl | sudo tee /dev/usb/lp0 > /dev/null
```

---

## Páginas Relacionadas

- [Importando Arquivos](importing) - Trazendo designs para o Rayforge
- [Formatos Suportados](formats) - Detalhes de formatos de arquivo
- [Dialeto G-code](../reference/gcode-dialects.md) - Diferenças de dialeto
- [Hooks & Macros](../machine/hooks-macros.md) - Personalizando a saída
- [Visualização 3D](../ui/3d-preview.md) - Visualizar antes de exportar
