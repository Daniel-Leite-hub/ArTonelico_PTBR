# Ar tonelico: Melody of Elemia • PT-BR v0.9.1-beta

Agora é possível aplicar a tradução de **AT1 Undub** pelo celular. Obrigado a [KunioUrameshi pela sugestão na issue #1](https://github.com/Daniel-Leite-hub/ArTonelico_PTBR/issues/1).

[Baixar o patch .xdelta (1,39 MiB)](https://github.com/Daniel-Leite-hub/ArTonelico_PTBR/releases/download/v0.9.1-beta/ArTonelico_PTBR_Undub_v0.9.1-beta.xdelta) · [Todos os arquivos da versão](https://github.com/Daniel-Leite-hub/ArTonelico_PTBR/releases/tag/v0.9.1-beta)

## Qual arquivo baixar?

| Uso | Arquivo |
|---|---|
| Celular, Linux, macOS ou Windows | `ArTonelico_PTBR_Undub_v0.9.1-beta.xdelta` |
| Windows, com aplicação em um clique | `Aplicador_ArTonelico_PTBR.exe` |
| Edição e revisão no Windows | `ArTonelico_PTBR_Studio_v0.9.1-beta.zip` |

**Escolha apenas um método de aplicação.** Se a sua ISO em português já tem o SHA-256 de saída indicado abaixo, você já possui a mesma tradução. A novidade é a distribuição. Os vídeos e as vozes continuam como na edição Undub.

## Antes de começar

Use sua própria ISO **Undub americana, com vozes japonesas**, identificada pelo executável `SLUS_214.45`. Guarde o arquivo original. Reserve pelo menos 4 GB livres para a saída, além da ISO que já está no aparelho. Alguns aplicativos precisam de espaço extra para cópias temporárias.

| Arquivo | Bytes | SHA-256 |
|---|---:|---|
| ISO Undub de entrada | 3.110.580.224 | `9445fa79b209666eb4f64dbbdc018056c29238f35e021f30757b28249bb2a43f` |
| Patch .xdelta | 1.452.903 | `d18659f2b1515b94d0dbea434e7ea4849bedfe990b1125164047a4bed2ef5007` |
| ISO PT-BR de saída | 3.324.880.896 | `fe182a24afac6beabb0ecb7776ebefb45c327e4b2b48f5c8a435bcab62a88923` |

Uma ISO já modificada, a edição japonesa e a edição americana com dublagem inglesa não servem como base. Extraia a ISO se estiver em ZIP ou 7z. Se o aplicativo indicar erro de checksum, mantenha a verificação ligada e confira a origem e o patch. No PowerShell, use `Get-FileHash -LiteralPath ".\AT1.iso" -Algorithm SHA256`, ajustando o nome do arquivo.

## Pelo celular

Em um aplicativo compatível com **xdelta3/VCDIFF e arquivos maiores que 3 GB**, selecione a ISO no campo de arquivo original, o `.xdelta` no campo de patch e um novo arquivo `.iso` como destino. Confira o SHA-256 do resultado antes de transferir o jogo para o PS2.

### Android com Termux

O [Termux oferece o pacote xdelta3](https://github.com/termux/termux-packages/tree/master/packages/xdelta3). Salve o patch e a ISO na pasta **Download** do armazenamento interno. Para usar os comandos abaixo, dê à ISO de entrada o nome `AT1.iso`. Conceda acesso ao armazenamento quando solicitado.

```sh
pkg update
pkg install xdelta3
termux-setup-storage
cd ~/storage/downloads
sha256sum AT1.iso ArTonelico_PTBR_Undub_v0.9.1-beta.xdelta
```

Confira os dois valores na tabela. Se coincidirem, aplique a tradução e verifique a saída.

```sh
xdelta3 -d -s AT1.iso ArTonelico_PTBR_Undub_v0.9.1-beta.xdelta AT1_PTBR.iso
sha256sum AT1_PTBR.iso
```

## Pelo computador

**Delta Patcher** — Baixe o [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) para o seu sistema. Trabalhe sobre uma cópia da ISO, pois o programa pode substituir o arquivo selecionado.

1. No modo de aplicação, escolha a cópia da ISO Undub em **Original file**.
2. Em **XDelta patch**, escolha o arquivo `.xdelta`. Deixe a verificação de integridade ativa.
3. Clique em **Apply patch** e confira o SHA-256 da ISO resultante.

**Aplicador do projeto para Windows** — Execute `Aplicador_ArTonelico_PTBR.exe`, selecione a ISO original, escolha um nome de saída livre e clique em **Aplicar tradução na ISO**. O programa já inclui a tradução e dispensa Python.

## Studio portátil

Para editar textos, extraia **todo o ZIP** e abra `ArTonelico_PTBR_Studio.exe` com a pasta `_internal` ao lado. Use **Abrir projeto** com uma cópia do [catálogo da versão](https://github.com/Daniel-Leite-hub/ArTonelico_PTBR/blob/v0.9.1-beta/release/ArTonelico_PTBR_adaptado_108_20260926.atproj) ou crie um projeto a partir da sua ISO. O Studio é opcional para quem só quer jogar.

## O que foi verificado

- A aplicação pelo xdelta3 3.2.2 e pelo [decodificador do Delta Patcher 3.1.6](https://github.com/marco-calautti/xdelta/tree/ab959ecd9a471a0dec5babc3de9d1e27ca25ffa8), compilado para o teste, reproduziu o SHA-256 da ISO reconstruída pelo projeto.
- O compilador conferiu 32.641 textos, sendo 31.821 revisados e 820 automáticos. Preservou 212 entradas bloqueadas no idioma original. Nenhuma tradução foi descartada por falta de espaço.
- A verificação foi feita no Windows. A interface do Delta Patcher, o fluxo no Android e a execução no PCSX2 e no PS2 via OPL ainda precisam de testes desta versão. Quatro textos realocados no executável precisam de conferência em jogo.

Para testar, inicie a ISO traduzida do zero antes de carregar o seu progresso. Se encontrar um problema, [abra uma issue](https://github.com/Daniel-Leite-hub/ArTonelico_PTBR/issues/new) com a versão, a ferramenta usada, a cena e uma captura ou transcrição. No PS2, informe a versão do OPL e a forma de carregamento. Evite anexar o jogo.
