// Importa o módulo do Minecraft.
import { world } from "@minecraft/server";

// Define a URL do seu servidor Flask.
// Substitua o IP_DO_SEU_PC pelo seu endereço IPv4.
const SERVER_URL = "http://10.0.0.145:5000/pokemon/random";

// Escuta por mensagens no chat.
world.events.beforeChat.subscribe(async (chatEvent) => {
    // Evita que a mensagem do comando apareça no chat.
    chatEvent.cancel = true;

    const player = chatEvent.sender;
    const message = chatEvent.message.toLowerCase();

    // Comando para gerar o Pokémon.
    if (message === "!spawn_pokemon") {
        player.runCommandAsync("say Tentando encontrar um Pokémon...");

        try {
            // Faz a requisição HTTP para o seu servidor.
            const response = await fetch(SERVER_URL);
            
            if (!response.ok) {
                throw new Error(`Erro HTTP: ${response.status}`);
            }

            const data = await response.json();
            const pokemonName = data.name;

            // Invoca uma entidade no mundo e dá a ela o nome do Pokémon.
            player.runCommandAsync(`summon pig ~ ~1 ~`);
            player.runCommandAsync(`tag @e[type=pig,c=1] add pokemon`);
            player.runCommandAsync(`tellraw @a {"rawtext":[{"text":"A wild ${pokemonName} has appeared!"}]}`);
            
            // Opcional: Tenta nomear a entidade.
            player.runCommandAsync(`execute as @e[type=pig,c=1] run say My name is ${pokemonName}!`);

        } catch (error) {
            console.error("Falha ao buscar Pokémon:", error);
            player.runCommandAsync("say Desculpe, não foi possível encontrar um Pokémon agora.");
        }
    }
});