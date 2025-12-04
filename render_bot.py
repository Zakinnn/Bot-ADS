#!/usr/bin/env python3
"""
BOT GRATUITO PARA RENDER.COM
Configuração automática
"""

import os
import time
import random
import requests
import threading
from datetime import datetime
import logging
from flask import Flask, Response
import json

# Configura logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configurações
CONFIG = {
    'target_url': 'https://noticias-tech.netlify.app',
    'pid': '373682',  # Seu PID do PlugRush
    'min_delay': 60,   # 1 minuto
    'max_delay': 300,  # 5 minutos
    'use_proxies': True,
    'stealth_mode': True
}

class RenderBot:
    def __init__(self):
        self.session_count = 0
        self.proxies = self.load_proxies()
        self.user_agents = self.load_user_agents()
        self.is_running = True
        
    def load_proxies(self):
        """Carrega proxies gratuitas"""
        proxy_sources = [
            "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=5000&country=all",
            "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt"
        ]
        
        proxies = []
        for url in proxy_sources:
            try:
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    lines = resp.text.strip().split('\n')
                    proxies.extend([f"http://{p.strip()}" for p in lines if ':' in p])
            except:
                continue
        
        logger.info(f"📡 {len(proxies)} proxies carregadas")
        return proxies
    
    def load_user_agents(self):
        """Lista de User-Agents"""
        return [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1'
        ]
    
    def get_random_proxy(self):
        """Retorna proxy aleatória"""
        if not self.proxies or not CONFIG['use_proxies']:
            return None
        return random.choice(self.proxies)
    
    def simulate_visit(self):
        """Simula uma visita ao site"""
        try:
            headers = {
                'User-Agent': random.choice(self.user_agents),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Cache-Control': 'max-age=0'
            }
            
            proxy = self.get_random_proxy()
            proxies = {'http': proxy, 'https': proxy} if proxy else None
            
            # Simula request com headers humanos
            response = requests.get(
                CONFIG['target_url'],
                headers=headers,
                proxies=proxies,
                timeout=30,
                allow_redirects=True
            )
            
            self.session_count += 1
            
            # Log de sucesso
            status = "✅" if response.status_code == 200 else "⚠️"
            logger.info(f"{status} Sessão {self.session_count} | Status: {response.status_code} | Proxy: {proxy[:30] if proxy else 'None'}")
            
            # Simula tempo na página (mesmo sem renderizar)
            time.sleep(random.uniform(3, 8))
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro na sessão: {str(e)}")
            return False
    
    def run_continuous(self):
        """Roda continuamente"""
        logger.info("🚀 Iniciando Render Bot...")
        logger.info(f"🎯 Target: {CONFIG['target_url']}")
        logger.info(f"🔧 PID: {CONFIG['pid']}")
        
        while self.is_running:
            try:
                self.simulate_visit()
                
                # Delay aleatório entre visitas
                delay = random.randint(CONFIG['min_delay'], CONFIG['max_delay'])
                logger.info(f"⏸️ Próxima visita em {delay} segundos")
                time.sleep(delay)
                
            except KeyboardInterrupt:
                logger.info("🛑 Interrompido pelo usuário")
                break
            except Exception as e:
                logger.error(f"⚠️ Erro no loop: {e}")
                time.sleep(60)  # Espera 1 minuto em caso de erro
    
    def stop(self):
        """Para o bot"""
        self.is_running = False
        logger.info("🛑 Parando bot...")

# Flask app para Render (obrigatório)
app = Flask(__name__)
bot = RenderBot()

@app.route('/')
def home():
    """Página principal - Render precisa disso"""
    stats = {
        'status': 'online',
        'sessions': bot.session_count,
        'target': CONFIG['target_url'],
        'pid': CONFIG['pid'],
        'timestamp': datetime.now().isoformat()
    }
    
    # Inicia uma sessão quando alguém acessa
    threading.Thread(target=bot.simulate_visit, daemon=True).start()
    
    return Response(
        json.dumps(stats, indent=2),
        mimetype='application/json'
    )

@app.route('/health')
def health():
    """Endpoint de health check"""
    return {'status': 'healthy', 'timestamp': datetime.now().isoformat()}

@app.route('/stats')
def stats():
    """Estatísticas do bot"""
    return {
        'total_sessions': bot.session_count,
        'proxies_loaded': len(bot.proxies),
        'is_running': bot.is_running,
        'config': CONFIG
    }

@app.route('/start')
def start_bot():
    """Inicia o bot em background"""
    if not bot.is_running:
        bot.is_running = True
        threading.Thread(target=bot.run_continuous, daemon=True).start()
    return {'status': 'started'}

@app.route('/stop')
def stop_bot():
    """Para o bot"""
    bot.stop()
    return {'status': 'stopped'}

def run_bot_in_background():
    """Inicia o bot em thread separada"""
    bot_thread = threading.Thread(target=bot.run_continuous, daemon=True)
    bot_thread.start()
    logger.info("🤖 Bot iniciado em background")

# Inicia o bot quando o app carrega
if __name__ == '__main__':
    # Inicia bot em background
    run_bot_in_background()
    
    # Inicia Flask app (Render requer isso)
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port, debug=False)