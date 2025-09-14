# Implantando um Pod a partir de um Dockerfile no Minikube e Testando o Autoscaling (HPA)

## Visão Geral

Este guia documenta dois experimentos que realizei em um cluster Kubernetes local (Minikube):

1. **Aplicação FastAPI (`meu-app`)** construída a partir de um Dockerfile - presente no src desse projeto -.
2. **Aplicação PHP (`php-apache`)** usada como comparação para testar o escalonamento automático (HPA).

**Observação principal:** com meu gerador de carga, a aplicação FastAPI quase não consumiu CPU (≈1–4% em um único pod), então **o HPA não escalou**. Já a aplicação PHP chegou a **7 réplicas** quando a utilização de CPU ficou em torno de 250% do alvo de 50%.

---

## Pré-requisitos

* **Minikube** rodando localmente.
* **Docker** configurado (imagem carregada no Minikube).
* **Metrics Server** habilitado no Minikube (necessário para o HPA ler métricas de CPU):

  ```bash
  minikube addons enable metrics-server
  ```

---

## Parte A — Construindo a imagem e executando a aplicação FastAPI

### 1) Construir a imagem a partir do Dockerfile

No diretório do projeto:

```bash
cd src
docker build -t meu-ping:1.0 .
```

### 2) Carregar a imagem no Minikube

```bash
minikube image load meu-ping:1.0
```

### 3) Criar o Deployment da aplicação FastAPI

O container expõe a porta **8000**:

```bash
kubectl create deployment meu-app --image=meu-ping:1.0 --port=8000
```

### 4) Expor como Service NodePort

Mapear porta externa **8080** para a porta interna **8000**:

```bash
kubectl expose deployment meu-app --type=NodePort --port=8080 --target-port=8000
```

### 5) Acessar o serviço

```bash
minikube service meu-app
```

**Resultado:** A aplicação FastAPI respondeu corretamente.
**Teste de carga:** com o loop de `wget` (ver Parte C), a CPU ficou em **\~1–4%** em um pod, não atingindo o limite do HPA.

---

## Parte B — Testando com a aplicação PHP para comparar

Se ainda não tiver um Deployment do `php-apache`, pode criar um simples:

```bash
kubectl create deployment php-apache --image=php:apache --port=80
kubectl expose deployment php-apache --type=ClusterIP --port=80
```

### 1) Criar um HPA para o `php-apache`

Definir alvo de utilização média de CPU em **50%**, com mínimo de **1** e máximo de **10** pods:

```bash
kubectl autoscale deployment php-apache --cpu-percent=50 --min=1 --max=10
```

Saída esperada:

```
horizontalpodautoscaler.autoscaling/php-apache autoscaled
```

### 2) Verificar o HPA

```bash
kubectl get hpa
```

Exemplo logo após a criação:

```
NAME         REFERENCE                     TARGET    MINPODS   MAXPODS   REPLICAS   AGE
php-apache   Deployment/php-apache/scale   0% / 50%  1         10        1          18s
```

---

## Parte C — Gerando carga e observando o escalonamento

### 1) Gerar carga com BusyBox

Criar um pod que faz requisições contínuas com `wget`:

```bash
kubectl run -i --tty load-generator --rm --image=busybox:1.28 --restart=Never -- \
/bin/sh -c "while sleep 0.01; do wget -q -O- http://php-apache; done"
```

> Para o FastAPI, basta trocar o endereço para o nome/porta do serviço correspondente.
> **Nota:** Esse loop é leve demais para estressar a aplicação FastAPI.

### 2) Acompanhar o HPA

```bash
kubectl get hpa php-apache --watch
```

Escalonamento observado:

```
NAME         REFERENCE                     TARGET      MINPODS   MAXPODS   REPLICAS   AGE
php-apache   Deployment/php-apache/scale   250% / 50%  1         10        7         3m
```

---

## Resultados e Observações

* **FastAPI (`meu-app`)**

  * CPU permaneceu em **\~1–4%** com um pod.
  * **Não houve escalonamento**, pois o alvo de 50% não foi atingido.

* **PHP (`php-apache`)**

  * Sob mesma carga, o consumo de CPU foi bem maior.
  * **HPA escalou para 7 réplicas**, pois a CPU atingiu \~250% contra o alvo de 50%.

**Diferença:** a FastAPI lida muito bem com requisições pequenas, mantendo baixo uso de CPU, enquanto o PHP consome mais CPU para as mesmas requisições, facilitando observar o HPA.

## Conclusão

* O **FastAPI** foi implantado com sucesso, mas **não escalou** sob carga leve.
* O **PHP** atingiu rapidamente altos níveis de CPU e **escalou até 7 réplicas**, demonstrando bem o funcionamento do HPA.