"""Testes dos modelos Pydantic baseados na OpenAPI real do PNCP."""

from datetime import date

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

    def test_nested_orgao_completo(self):
        """Preserva localização e classificação que a API devolve aninhadas."""
        c = Contrato(
            anoContrato=2024,
            sequencialContrato=1,
            numeroContratoEmpenho="001/2024",
            objetoContrato="X",
            orgaoEntidade={
                "cnpj": "01612441000107",
                "razaoSocial": "MUNICIPIO DE BELA VISTA DO CAROBA",
                "poderId": "N",
                "esferaId": "M",
            },
            unidadeOrgao={
                "ufSigla": "PR",
                "ufNome": "Paraná",
                "codigoUnidade": "1",
                "nomeUnidade": "Prefeitura Municipal de Bela Vista da Caroba",
                "municipioNome": "Bela Vista da Caroba",
                "codigoIbge": "4102752",
            },
        )
        assert c.municipio_nome == "Bela Vista da Caroba"
        assert c.codigo_ibge == "4102752"
        assert c.orgao_uf_nome == "Paraná"
        assert c.unidade_codigo == "1"
        assert c.orgao_poder_id == "N"
        assert c.orgao_esfera_id == "M"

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

    def test_nested_orgao_completo(self):
        """Payload real de /contratacoes/publicacao, com unidadeOrgao inteira."""
        c = Contratacao(
            anoCompra=2026,
            sequencialCompra=131,
            numeroCompra="131",
            objetoCompra="Aquisição de medicamentos",
            orgaoEntidade={
                "cnpj": "01612441000107",
                "razaoSocial": "MUNICIPIO DE BELA VISTA DO CAROBA",
                "poderId": "N",
                "esferaId": "M",
            },
            unidadeOrgao={
                "ufSigla": "PR",
                "ufNome": "Paraná",
                "codigoUnidade": "1",
                "nomeUnidade": "Prefeitura Municipal de Bela Vista da Caroba",
                "municipioNome": "Bela Vista da Caroba",
                "codigoIbge": "4102752",
            },
        )
        assert c.orgao_uf == "PR"
        assert c.orgao_uf_nome == "Paraná"
        assert c.municipio_nome == "Bela Vista da Caroba"
        assert c.codigo_ibge == "4102752"
        assert c.unidade_codigo == "1"
        assert c.orgao_poder_id == "N"
        assert c.orgao_esfera_id == "M"

    def test_campos_de_localizacao_ausentes_ficam_none(self):
        """Nem todo payload traz unidadeOrgao completa."""
        c = Contratacao(
            anoCompra=2024,
            sequencialCompra=1,
            numeroCompra="1",
            objetoCompra="X",
            unidadeOrgao={"nomeUnidade": "Unidade Sem Localização"},
        )
        assert c.unidade_nome == "Unidade Sem Localização"
        assert c.municipio_nome is None
        assert c.codigo_ibge is None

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

    def test_unidade_plana(self):
        """AtaRegistroPrecoPeriodoDTO traz a unidade em campos planos.

        Antes deste alias, ``unidade_nome`` ficava sempre ``None`` mesmo
        com o dado presente no payload.
        """
        a = Ata(
            numeroAtaRegistroPreco="001/2024",
            anoAta=2024,
            objetoContratacao="X",
            nomeUnidadeOrgao="Secretaria de Saúde",
            codigoUnidadeOrgao="12345",
        )
        assert a.unidade_nome == "Secretaria de Saúde"
        assert a.unidade_codigo == "12345"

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
