class Graus:
    SEXO_MASCULINO = 'M'
    SEXO_FEMININO = 'F'

    NORMAL = 'normal'
    DIMINUIDO = 'diminuido'
    AUMENTADO = 'aumentado'
    DISCRETO = 'discreto'
    MODERADO = 'moderado'
    IMPORTANTE = 'importante'

    def __init__(self, grau_masculino, grau_feminino):
        self.grau_masculino = grau_masculino
        self.grau_feminino = grau_feminino

    def _get_grau_intervalo(self, graus, valor):
        if valor < graus[0]:
            return Graus.DIMINUIDO

        if valor > graus[1]:
            return Graus.AUMENTADO

        return Graus.NORMAL

    def _get_grau_limite(self, graus, valor):
        operacao = 'valor %s' % graus[0].replace(',', '.')
        if not eval(operacao) and '<' in graus[0]:
            return Graus.AUMENTADO

        if not eval(operacao) and '>' in graus[0]:
            return Graus.DIMINUIDO

        return Graus.NORMAL

    def _get_grau_crescente(self, graus, valor):
        if valor >= graus[0] and valor < graus[1]:
            return Graus.NORMAL

        if valor >= graus[1] and valor < graus[2]:
            return Graus.DISCRETO

        if valor >= graus[2] and valor < graus[3]:
            return Graus.MODERADO

        if valor >= graus[3]:
            return Graus.IMPORTANTE

        return ''

    def _get_grau_decrescente(self, graus, valor):
        if valor > graus[1] and valor <= graus[0]:
            return Graus.NORMAL

        if valor > graus[2] and valor <= graus[1]:
            return Graus.DISCRETO

        if valor > graus[3] and valor <= graus[2]:
            return Graus.MODERADO

        if valor <= graus[3]:
            return Graus.IMPORTANTE

        return ''

    def get_grau(self, sexo, valor):
        graus = self.grau_feminino

        if sexo.upper() == Graus.SEXO_MASCULINO.upper():
            graus = self.grau_masculino

        if graus is None or valor is None:
            return None

        if isinstance(graus[0], str):
            return self._get_grau_limite(graus, valor)

        if len(graus) == 2:
            return self._get_grau_intervalo(graus, valor)

        if graus[0] < graus[1]:
            return self._get_grau_crescente(graus, valor)

        return self._get_grau_decrescente(graus, valor)
