## @echo "$(YELLOW)Aguardando conexão do debugger na porta 5679 caso debug seja usado...$(NC)"
DOCKER_COMPOSE_DIR = .docker
DOCKER_COMPOSE_FILE = $(DOCKER_COMPOSE_DIR)/docker-compose.yml
DOCKER_COMPOSE = docker compose -f $(DOCKER_COMPOSE_FILE)


dev: ## Inicia o serviço da API em modo desenvolvimento com debugger
	@echo "$(GREEN)Iniciando o serviço da API em modo desenvolvimento...$(NC)"
	@docker compose -f $(DOCKER_COMPOSE_DIR)/docker-compose.yml up --build


