"""Testes dos modelos Pydantic baseados na OpenAPI real do PNCP."""

from datetime import date, datetime

from pypncp.models import (
    Ata,
    Contratacao,
    Contrato,
    OrgaoEntidade,
    Page,
    UnidadeOrgao,
)
from pypncp.resources.base import BaseResource


class TestOrgaoEntidade:
    def test_minimal(self):
        o = OrgaoEntidade(cnpj="00394502000144", razaoSocial="MGI")
        assert o.cnpj == "00394502000144"
        assert o.nome == "MGI"

    def test_populate_by_name(self):
        o = OrgaoEntidade(cnpj="1", razao_social="Teste")
        assert o.razao_social == "Teste"


class TestUnidadeOrgao:
    def test_minimal(self):
        u = UnidadeOrgao(codigoUnidade="1", nomeUnidade="Setor de Compras")
        assert u.codigo_unidade == "1"
        assert u.nome_unidade == "Setor de Compras"


class TestContrato:
    def test_minimal(self):
        c = Contrato(
            anoContrato=2024,
            sequencialContrato=1,
            numeroContratoEmpenho="001/2024",
            objetoContrato="Objeto do contrato",
        )
        assert c.ano_contrato == 2024
        assert c.objeto_contrato == "Objeto do contrato"
        assert c.numero_contrato_empenho == "001/2024"

    def test_ignores_extra_fields(self):
        """Model com extra='ignore' não quebra com campos inesperados."""
        c = Contrato(
            anoContrato=2024,
            sequencialContrato=1,
            numeroContratoEmpenho="001/2024",
            objetoContrato="X",
            campoInexistente="deve ser ignorado",
        )
        assert c.ano_contrato == 2024

    def test_dates(self):
        c = Contrato(
            anoContrato=2024,
            sequencialContrato=1,
            numeroContratoEmpenho="001/2024",
            objetoContrato="X",
            dataAssinatura="2024-01-15",
        )
        assert c.data_assinatura == date(2024, 1, 15)

    def test_nested_orgao(self):
        """Valida que _flatten_orgao extrai campos de orgaoEntidade/unidadeOrgao."""
        c = Contrato(
            anoContrato=2024,
            sequencialContrato=1,
            numeroContratoEmpenho="001/2024",
            objetoContrato="X",
            orgaoEntidade={
                "cnpj": "00394502000144",
                "razaoSocial": "MGI",
            },
            unidadeOrgao={
                "ufSigla": "DF",
                "nomeUnidade": "Unidade Central",
            },
        )
        assert c.orgao_cnpj == "00394502000144"
        assert c.orgao_nome == "MGI"
        assert c.orgao_uf == "DF"
        assert c.unidade_nome == "Unidade Central"

    def test_repr(self):
        c = Contrato(
            anoContrato=2024,
            sequencialContrato=1,
            numeroContratoEmpenho="001/2024",
            objetoContrato="X",
        )
        r = repr(c)
        assert "Contrato(" in r
        assert "001/2024" in r


class TestContratacao:
    def test_minimal(self):
        c = Contratacao(
            anoCompra=2024,
            sequencialCompra=1,
            numeroCompra="001/2024",
            objetoCompra="Compra de exemplo",
        )
        assert c.ano_compra == 2024
        assert c.objeto_compra == "Compra de exemplo"

    def test_srp_default(self):
        c = Contratacao(
            anoCompra=2024,
            sequencialCompra=1,
            numeroCompra="001/2024",
            objetoCompra="X",
        )
        assert c.srp is None

    def test_nested_orgao(self):
        """Valida que _flatten_orgao extrai campos de orgaoEntidade/unidadeOrgao."""
        c = Contratacao(
            anoCompra=2024,
            sequencialCompra=1,
            numeroCompra="001/2024",
            objetoCompra="X",
            orgaoEntidade={
                "cnpj": "00394502000144",
                "razaoSocial": "MGI",
            },
            unidadeOrgao={
                "ufSigla": "DF",
                "nomeUnidade": "Unidade Central",
            },
        )
        assert c.orgao_cnpj == "00394502000144"
        assert c.orgao_nome == "MGI"
        assert c.orgao_uf == "DF"
        assert c.orgao_entidade is not None
        assert c.orgao_entidade.poder_id is None
        assert c.unidade_orgao is not None
        assert c.unidade_orgao.nome_unidade == "Unidade Central"

    def test_campos_completos_da_publicacao(self):
        c = Contratacao(
            anoCompra=2026,
            sequencialCompra=10,
            numeroCompra="010/2026",
            objetoCompra="Serviços de manutenção",
            dataInclusao="2026-08-28T18:12:00",
            dataAtualizacao="2026-08-28T18:13:00",
            dataEncerramentoProposta="2026-09-10T17:00:00",
            modoDisputaId=1,
            modoDisputaNome="Aberto",
            tipoInstrumentoConvocatorioCodigo=1,
            tipoInstrumentoConvocatorioNome="Edital",
            situacaoCompraId=1,
            situacaoCompraNome="Divulgada no PNCP",
            amparoLegal={
                "codigo": 2,
                "nome": "Lei 14.133/2021",
                "descricao": "Pregão",
            },
            fontesOrcamentarias=[
                {
                    "codigo": 1,
                    "nome": "Tesouro",
                    "descricao": "Recursos próprios",
                    "dataInclusao": "2026-08-28T18:12:00",
                }
            ],
            emendaParlamentar=False,
            justificativaPresencial="Hipótese prevista em lei",
            linkSistemaOrigem="https://compras.exemplo.gov.br/10",
            linkProcessoEletronico="https://processo.exemplo.gov.br/10",
            usuarioNome="Plataforma de compras",
            orgaoSubRogado={
                "cnpj": "11111111000111",
                "razaoSocial": "Órgão sub-rogado",
                "poderId": "E",
                "esferaId": "E",
            },
            unidadeSubRogada={
                "codigoUnidade": "123",
                "nomeUnidade": "Unidade sub-rogada",
                "ufSigla": "DF",
            },
        )

        assert c.data_inclusao == datetime(2026, 8, 28, 18, 12)
        assert c.data_atualizacao == datetime(2026, 8, 28, 18, 13)
        assert c.data_encerramento_proposta == datetime(2026, 9, 10, 17)
        assert c.modo_disputa_id == 1
        assert c.tipo_instrumento_convocatorio_nome == "Edital"
        assert c.situacao_compra_id == 1
        assert c.amparo_legal is not None
        assert c.amparo_legal.codigo == 2
        assert c.fontes_orcamentarias[0].nome == "Tesouro"
        assert c.orgao_sub_rogado is not None
        assert c.orgao_sub_rogado.poder_id == "E"
        assert c.unidade_sub_rogada is not None
        assert c.unidade_sub_rogada.codigo_unidade == "123"
        assert c.link_sistema_origem == "https://compras.exemplo.gov.br/10"
        assert c.usuario_nome == "Plataforma de compras"

    def test_situacao_compra_aceita_enum_textual_da_openapi(self):
        c = Contratacao(
            anoCompra=2026,
            sequencialCompra=1,
            numeroCompra="001/2026",
            objetoCompra="X",
            situacaoCompraId="2",
        )
        assert c.situacao_compra_id == 2

    def test_amparo_legal_aceita_objeto_retornado_pela_api(self):
        c = Contratacao(
            anoCompra=2026,
            sequencialCompra=1,
            numeroCompra="001/2026",
            objetoCompra="X",
            amparoLegal={
                "codigo": 1,
                "nome": "Lei nº 14.133/2021",
                "descricao": "Legislação aplicável",
            },
        )

        assert c.amparo_legal is not None
        assert c.amparo_legal.codigo == 1
        assert c.amparo_legal.nome == "Lei nº 14.133/2021"
        assert c.amparo_legal.descricao == "Legislação aplicável"

    def test_campos_exclusivos_da_consulta_especifica(self):
        c = Contratacao(
            anoCompra=2026,
            sequencialCompra=1,
            numeroCompra="001/2026",
            objetoCompra="X",
            orcamentoSigilosoCodigo=2,
            orcamentoSigilosoDescricao="Parcialmente sigiloso",
            existeResultado=True,
        )
        assert c.orcamento_sigiloso_codigo == 2
        assert c.orcamento_sigiloso_descricao == "Parcialmente sigiloso"
        assert c.existe_resultado is True

    def test_repr(self):
        c = Contratacao(
            anoCompra=2024,
            sequencialCompra=1,
            numeroCompra="001/2024",
            objetoCompra="X",
        )
        r = repr(c)
        assert "Contratacao(" in r
        assert "001/2024" in r


class TestAta:
    def test_minimal(self):
        a = Ata(
            numeroAtaRegistroPreco="001/2024",
            anoAta=2024,
            objetoContratacao="Objeto da ata",
        )
        assert a.numero_ata_registro_preco == "001/2024"
        assert a.objeto_contratacao == "Objeto da ata"

    def test_cancelado_default(self):
        a = Ata(
            numeroAtaRegistroPreco="001/2024",
            anoAta=2024,
            objetoContratacao="X",
        )
        assert a.cancelado is None

    def test_repr(self):
        a = Ata(
            numeroAtaRegistroPreco="001/2024",
            anoAta=2024,
            objetoContratacao="X",
        )
        r = repr(a)
        assert "Ata(" in r
        assert "001/2024" in r


class TestPage:
    def test_empty_page(self):
        p = Page(
            data=[],
            numeroPagina=1,
            totalPaginas=0,
            totalRegistros=0,
            paginasRestantes=0,
            empty=True,
        )
        assert p.items == []
        assert not p.has_more

    def test_has_more(self):
        p = Page(
            data=[1, 2],
            numeroPagina=1,
            totalPaginas=3,
            totalRegistros=30,
            paginasRestantes=2,
            empty=False,
        )
        assert p.has_more

    def test_no_more(self):
        p = Page(
            data=[],
            numeroPagina=3,
            totalPaginas=3,
            totalRegistros=30,
            paginasRestantes=0,
            empty=True,
        )
        assert not p.has_more

    def test_items_alias(self):
        """items é alias para data."""
        p = Page[int](
            data=[1, 2, 3],
            numeroPagina=1,
            totalPaginas=1,
            totalRegistros=3,
            paginasRestantes=0,
            empty=False,
        )
        assert p.items == [1, 2, 3]

    def test_populate_by_name(self):
        p = Page(
            data=[1, 2],
            numero_pagina=1,
            total_paginas=2,
            total_registros=20,
            paginas_restantes=1,
            empty=False,
        )
        assert p.numero_pagina == 1
        assert p.total_paginas == 2

    async def test_aiter(self):
        """Page pode ser usado como iterador assíncrono."""
        p = Page[int](
            data=[10, 20, 30],
            numeroPagina=1,
            totalPaginas=1,
            totalRegistros=3,
            paginasRestantes=0,
            empty=False,
        )
        results = []
        async for item in p:
            results.append(item)
        assert results == [10, 20, 30]


class TestFmtData:
    def test_string_yyyy_mm_dd(self):
        assert BaseResource._fmt_data("2025-01-01") == "20250101"

    def test_string_yyyymmdd(self):
        assert BaseResource._fmt_data("20250101") == "20250101"

    def test_date_object(self):
        assert BaseResource._fmt_data(date(2025, 1, 1)) == "20250101"
