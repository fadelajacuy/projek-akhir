                self.score += 10
                self.collected_coins += 1
                if self.sound_coin: self.sound_coin.play()
                
        # Check if all coins collected -> Respawn!
        if self.collected_coins >= self.total_coins:
            self.respawn_coins()

    def draw_maze(self):
        # Draw Background (Ocean)
        self.screen.fill(COLOR_BG)
        
        # Draw UI Background
        pygame.draw.rect(self.screen, COLOR_UI_BG, (0, 0, SCREEN_WIDTH, UI_HEIGHT))

        for r in range(ROWS):
            for c in range(COLS):
                x = c * TILE_SIZE
                y = r * TILE_SIZE + UI_HEIGHT
                
                if MAZE_LAYOUT[r][c] == '1':
                    # Draw Wall
                    pygame.draw.rect(self.screen, COLOR_WALL, (x, y, TILE_SIZE, TILE_SIZE))
                    # Draw inner highlight for 3D/stone effect
                    pygame.draw.rect(self.screen, COLOR_WALL_HIGHLIGHT, (x+2, y+2, TILE_SIZE-4, TILE_SIZE-4))
                    pygame.draw.rect(self.screen, COLOR_WALL, (x+4, y+4, TILE_SIZE-8, TILE_SIZE-8))
                else:
                    # Draw Path (Sand)
                    pygame.draw.rect(self.screen, COLOR_PATH, (x, y, TILE_SIZE, TILE_SIZE))

    def draw_ui(self):
        # Score
        score_text = self.font_med.render(f"Gold: {self.score}", True, COLOR_GOLD)
        self.screen.blit(score_text, (20, 15))
        
        # High Score
        hi_text = self.font_small.render(f"Best: {self.high_score}", True, COLOR_TEXT)
        self.screen.blit(hi_text, (SCREEN_WIDTH - hi_text.get_width() - 20, 20))

    def draw_game_over(self):
        # Dim background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Text
        go_text = self.font_large.render("GAME OVER", True, COLOR_BANDANA)
        self.screen.blit(go_text, (SCREEN_WIDTH//2 - go_text.get_width()//2, SCREEN_HEIGHT//2 - 80))
        
        score_text = self.font_med.render(f"Final Score: {self.score}", True, COLOR_GOLD)
        self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2 - 20))
        
        hi_text = self.font_med.render(f"Highest Score: {self.high_score}", True, COLOR_TEXT)
        self.screen.blit(hi_text, (SCREEN_WIDTH//2 - hi_text.get_width()//2, SCREEN_HEIGHT//2 + 15))

        # Restart Button
        btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 + 60, 160, 50)
        pygame.draw.rect(self.screen, COLOR_GOLD, btn_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLOR_GOLD_DARK, btn_rect, 4, border_radius=10)
        
        btn_text = self.font_med.render("RESTART", True, COLOR_BG)
        self.screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width()//2, btn_rect.centery - btn_text.get_height()//2))

    def draw(self):
        self.draw_maze()
        
        for coin in self.coins:
            coin.draw(self.screen)
            
        for enemy in self.enemies:
            enemy.draw(self.screen)
            
        self.player.draw(self.screen)
        self.draw_ui()
        
        if self.state == "game_over":
            self.draw_game_over()
            
        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

# ==========================================
# 5. ENTRY POINT
# ==========================================
if __name__ == "__main__":
    game = Game()
    game.run()