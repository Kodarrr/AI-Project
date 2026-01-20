# AI Battle Arena

A competitive AI simulation game built with Python and Pygame, where two AI-controlled players navigate a dynamic grid world to reach their goals while strategically blocking each other and collecting health coins.

## Features

- **Tournament Mode**: Automated battles between AI players
- **Dynamic Grid World**: Procedurally generated maps with obstacles, hazards, and health coins
- **Real-time Strategy**: Players can place blocks to impede opponents
- **Sound Effects**: Immersive audio feedback for actions and events
- **Performance Rating**: Fuzzy logic-based evaluation system for game analysis
- **Fair Position Generation**: Ensures balanced starting positions for competitive play

## Algorithms Used

This project implements several AI and game algorithms:

### Pathfinding
- **A* Algorithm**: Used for efficient pathfinding from start to goal positions. The implementation uses Manhattan distance as the heuristic function for optimal performance in grid-based environments.

### Decision Making
- **Fuzzy Logic System**: Employed for rating and evaluating game performance. The system fuzzifies three key metrics:
  - **Efficiency**: Path efficiency (0-100 scale)
  - **Defense**: Blocking and strategic positioning score
  - **Survival**: Health and hazard avoidance rating
- Uses triangular and trapezoidal membership functions for fuzzy set operations

### Game Mechanics
- **Aggressive AI Strategy**: Players have configurable aggression levels (0.7-0.9) that influence blocking behavior
- **Dynamic Blocking**: Players can place temporary blocks to create barriers
- **Health Management**: Players collect health coins and avoid hazards that reduce health

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Dependencies
The project requires the following Python packages:
- `pygame` - For game graphics and user interface

### Setup Instructions

1. **Clone or Download the Repository**
   ```
   git clone https://github.com/Kodarrr/AI-Project.git
   cd AI_Project_Final
   ```

2. **Install Dependencies**
   ```bash
   pip install pygame
   ```

3. **Run the Game**
   ```bash
   python main.py
   ```

## Project Structure

```
AI_Project_Final/
├── main.py              # Main game controller and entry point
├── ai_player.py         # AI player implementation with pathfinding and strategy
├── grid_world.py        # Grid world environment with terrain and rendering
├── pathfinder.py        # A* pathfinding algorithm implementation
├── fuzzy_logic.py       # Fuzzy logic performance rating system
├── position_generator.py # Fair position generation for balanced gameplay
├── menu_ui.py           # User interface components
├── constants.py         # Game configuration and constants
├── Sounds/              # Audio files for game effects
│   ├── health_reduce.mpeg
│   ├── running_sound.mpeg
│   └── Sounds/          # Additional sound directory
└── __pycache__/         # Python bytecode cache (auto-generated)
```

## How to Play

1. Run `main.py` to start the game
2. The game automatically sets up a tournament between two AI players
3. Watch as players navigate the grid, place blocks, and compete to reach their goals
4. The game ends when one player reaches their goal or runs out of health

## Working on the Project

### Development Setup

1. **Environment Setup**
   - Ensure Python 3.7+ is installed
   - Install required dependencies: `pip install pygame`

2. **Code Structure**
   - `main.py`: Entry point and game loop
   - `ai_player.py`: Core AI logic and player behavior
   - `grid_world.py`: Environment simulation
   - `pathfinder.py`: Pathfinding algorithms
   - `fuzzy_logic.py`: Performance evaluation
   - `constants.py`: Configuration constants

3. **Adding New Features**
   - Modify `constants.py` for game balance changes
   - Extend `AIPlayer` class for new AI behaviors
   - Update `GridWorld` for new terrain types
   - Enhance `FuzzyLogicRater` for additional metrics

4. **Testing**
   - Run the game with `python main.py`
   - Observe AI behavior in different scenarios
   - Use the fuzzy logic rater to analyze performance

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Configuration

Game settings can be modified in `constants.py`:
- Grid dimensions (`GRID_ROWS`, `GRID_COLS`)
- Game speed (`FPS`)
- Visual settings (colors, fonts)
- AI parameters (aggression ranges)

## License

This project is open-source. Please refer to the license file for details.

## Acknowledgments

- Built with Pygame for graphics and game loop management
- Implements classic AI algorithms for educational purposes
- Designed for demonstrating AI concepts in game environments