import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict, Counter
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class MegaMillionsAnalyzer:
    def __init__(self, data_file="wa_megamillions_cleaned.json"):
        with open(data_file, 'r') as f:
            self.raw_data = json.load(f)
        
        # Convert to DataFrame for easier analysis
        self.df = pd.DataFrame(self.raw_data)
        self.df['draw_date'] = pd.to_datetime(self.df['draw_date'])
        self.df['year'] = self.df['draw_date'].dt.year
        self.df['month'] = self.df['draw_date'].dt.month
        self.df['day_of_week'] = self.df['draw_date'].dt.day_name()
        
        # Flatten all main numbers for frequency analysis
        all_numbers = []
        for numbers in self.df['numbers']:
            all_numbers.extend(numbers)
        self.all_main_numbers = all_numbers
        
        # All mega balls
        self.all_mega_balls = self.df['mega_ball'].tolist()
        
        print(f"Loaded {len(self.df)} lottery drawings from {self.df['draw_date'].min().date()} to {self.df['draw_date'].max().date()}")
    
    def frequency_analysis(self):
        """Analyze frequency of all numbers"""
        print("\\n" + "="*50)
        print("FREQUENCY ANALYSIS")
        print("="*50)
        
        # Main numbers frequency
        main_freq = Counter(self.all_main_numbers)
        mega_freq = Counter(self.all_mega_balls)
        
        print(f"\\nMain Numbers (1-70) - Total draws: {len(self.all_main_numbers)}")
        print(f"Expected frequency per number: {len(self.all_main_numbers)/70:.1f}")
        print("\\nMost frequent main numbers:")
        for num, count in main_freq.most_common(10):
            print(f"  {num:2d}: {count:3d} times ({count/len(self.all_main_numbers)*100:.1f}%)")
        
        print("\\nLeast frequent main numbers:")
        for num, count in main_freq.most_common()[-10:]:
            print(f"  {num:2d}: {count:3d} times ({count/len(self.all_main_numbers)*100:.1f}%)")
        
        print(f"\\nMega Ball (1-25) - Total draws: {len(self.all_mega_balls)}")
        print(f"Expected frequency per mega ball: {len(self.all_mega_balls)/25:.1f}")
        print("\\nMost frequent mega balls:")
        for num, count in mega_freq.most_common(10):
            print(f"  {num:2d}: {count:3d} times ({count/len(self.all_mega_balls)*100:.1f}%)")
        
        # Create visualizations
        self._plot_frequency_analysis(main_freq, mega_freq)
        
        return main_freq, mega_freq
    
    def pattern_analysis(self):
        """Analyze number patterns and sequences"""
        print("\\n" + "="*50)
        print("PATTERN ANALYSIS")
        print("="*50)
        
        patterns = {
            'consecutive_pairs': 0,
            'consecutive_triplets': 0,
            'all_even': 0,
            'all_odd': 0,
            'mostly_low': 0,  # 4+ numbers <= 35
            'mostly_high': 0,  # 4+ numbers > 35
            'sum_ranges': defaultdict(int)
        }
        
        for _, row in self.df.iterrows():
            numbers = sorted(row['numbers'])
            
            # Check for consecutive pairs
            for i in range(len(numbers)-1):
                if numbers[i+1] - numbers[i] == 1:
                    patterns['consecutive_pairs'] += 1
                    break
            
            # Check for consecutive triplets
            for i in range(len(numbers)-2):
                if numbers[i+1] - numbers[i] == 1 and numbers[i+2] - numbers[i+1] == 1:
                    patterns['consecutive_triplets'] += 1
                    break
            
            # Even/Odd patterns
            even_count = sum(1 for n in numbers if n % 2 == 0)
            if even_count == 5:
                patterns['all_even'] += 1
            elif even_count == 0:
                patterns['all_odd'] += 1
            
            # High/Low patterns (using 35 as midpoint)
            low_count = sum(1 for n in numbers if n <= 35)
            if low_count >= 4:
                patterns['mostly_low'] += 1
            elif low_count <= 1:
                patterns['mostly_high'] += 1
            
            # Sum analysis
            total = sum(numbers)
            sum_range = f"{(total//50)*50}-{(total//50)*50+49}"
            patterns['sum_ranges'][sum_range] += 1
        
        total_draws = len(self.df)
        print(f"\\nPattern Analysis ({total_draws} total draws):")
        print(f"  Draws with consecutive pairs: {patterns['consecutive_pairs']} ({patterns['consecutive_pairs']/total_draws*100:.1f}%)")
        print(f"  Draws with consecutive triplets: {patterns['consecutive_triplets']} ({patterns['consecutive_triplets']/total_draws*100:.1f}%)")
        print(f"  All even numbers: {patterns['all_even']} ({patterns['all_even']/total_draws*100:.1f}%)")
        print(f"  All odd numbers: {patterns['all_odd']} ({patterns['all_odd']/total_draws*100:.1f}%)")
        print(f"  Mostly low numbers (4+ ≤ 35): {patterns['mostly_low']} ({patterns['mostly_low']/total_draws*100:.1f}%)")
        print(f"  Mostly high numbers (4+ > 35): {patterns['mostly_high']} ({patterns['mostly_high']/total_draws*100:.1f}%)")
        
        print("\\nSum distribution (ranges):")
        for sum_range in sorted(patterns['sum_ranges'].keys(), key=lambda x: int(x.split('-')[0])):
            count = patterns['sum_ranges'][sum_range]
            print(f"  {sum_range}: {count} ({count/total_draws*100:.1f}%)")
        
        self._plot_pattern_analysis(patterns)
        return patterns
    
    def temporal_analysis(self):
        """Analyze how patterns change over time"""
        print("\\n" + "="*50)
        print("TEMPORAL ANALYSIS")
        print("="*50)
        
        # Yearly trends
        yearly_stats = self.df.groupby('year').agg({
            'numbers': lambda x: [item for sublist in x for item in sublist],
            'mega_ball': 'count'
        }).reset_index()
        
        yearly_stats.columns = ['year', 'all_numbers', 'draw_count']
        
        # Calculate average number per year
        yearly_stats['avg_main_number'] = yearly_stats['all_numbers'].apply(
            lambda x: np.mean(x) if x else 0
        )
        
        print("\\nYearly Statistics:")
        print("Year | Draws | Avg Main Number")
        print("-" * 30)
        for _, row in yearly_stats.iterrows():
            print(f"{row['year']} | {row['draw_count']:5d} | {row['avg_main_number']:13.1f}")
        
        # Day of week analysis
        dow_stats = self.df.groupby('day_of_week').agg({
            'draw_date': 'count',
            'numbers': lambda x: np.mean([np.mean(nums) for nums in x])
        }).round(1)
        
        print("\\nDay of Week Analysis:")
        print("Day       | Draws | Avg Main Number")
        print("-" * 35)
        for day, stats in dow_stats.iterrows():
            print(f"{day:9s} | {int(stats['draw_date']):5d} | {stats['numbers']:13.1f}")
        
        # Monthly patterns
        monthly_stats = self.df.groupby('month').agg({
            'draw_date': 'count',
            'numbers': lambda x: np.mean([np.mean(nums) for nums in x]),
            'mega_ball': 'mean'
        }).round(1)
        
        print("\\nMonthly Analysis:")
        print("Month | Draws | Avg Main | Avg Mega")
        print("-" * 37)
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        for i, (month, stats) in enumerate(monthly_stats.iterrows(), 1):
            print(f"{months[i-1]:5s} | {int(stats['draw_date']):5d} | {stats['numbers']:8.1f} | {stats['mega_ball']:8.1f}")
        
        self._plot_temporal_analysis(yearly_stats, dow_stats, monthly_stats)
        return yearly_stats, dow_stats, monthly_stats
    
    def statistical_analysis(self):
        """Statistical analysis including hot/cold numbers and probability calculations"""
        print("\\n" + "="*50)
        print("STATISTICAL ANALYSIS")
        print("="*50)
        
        # Hot and cold numbers
        main_freq = Counter(self.all_main_numbers)
        mega_freq = Counter(self.all_mega_balls)
        
        # Expected frequency
        expected_main = len(self.all_main_numbers) / 70
        expected_mega = len(self.all_mega_balls) / 25
        
        # Hot numbers (significantly above expected)
        hot_main = [(num, count) for num, count in main_freq.items() 
                   if count > expected_main * 1.1]  # 10% above expected
        cold_main = [(num, count) for num, count in main_freq.items() 
                    if count < expected_main * 0.9]  # 10% below expected
        
        hot_mega = [(num, count) for num, count in mega_freq.items() 
                   if count > expected_mega * 1.1]
        cold_mega = [(num, count) for num, count in mega_freq.items() 
                    if count < expected_mega * 0.9]
        
        print(f"\\nExpected frequency: Main numbers = {expected_main:.1f}, Mega balls = {expected_mega:.1f}")
        
        print(f"\\nHot main numbers (>10% above expected):")
        for num, count in sorted(hot_main, key=lambda x: x[1], reverse=True):
            deviation = (count - expected_main) / expected_main * 100
            print(f"  {num:2d}: {count:3d} times (+{deviation:4.1f}%)")
        
        print(f"\\nCold main numbers (>10% below expected):")
        for num, count in sorted(cold_main, key=lambda x: x[1]):
            deviation = (expected_main - count) / expected_main * 100
            print(f"  {num:2d}: {count:3d} times (-{deviation:4.1f}%)")
        
        print(f"\\nHot mega balls (>10% above expected):")
        for num, count in sorted(hot_mega, key=lambda x: x[1], reverse=True):
            deviation = (count - expected_mega) / expected_mega * 100
            print(f"  {num:2d}: {count:3d} times (+{deviation:4.1f}%)")
        
        # Overdue analysis (numbers that haven't appeared recently)
        self._overdue_analysis()
        
        # Chi-square test for randomness
        from scipy.stats import chisquare
        
        # Test main numbers
        main_counts = [main_freq.get(i, 0) for i in range(1, 71)]
        chi2_main, p_main = chisquare(main_counts)
        
        mega_counts = [mega_freq.get(i, 0) for i in range(1, 26)]
        chi2_mega, p_mega = chisquare(mega_counts)
        
        print(f"\\nRandomness Test (Chi-square):")
        print(f"  Main numbers: χ² = {chi2_main:.2f}, p-value = {p_main:.4f}")
        print(f"  Mega balls: χ² = {chi2_mega:.2f}, p-value = {p_mega:.4f}")
        print(f"  {'Random' if p_main > 0.05 else 'Not random'} distribution for main numbers")
        print(f"  {'Random' if p_mega > 0.05 else 'Not random'} distribution for mega balls")
        
        self._plot_statistical_analysis(main_freq, mega_freq, expected_main, expected_mega)
        
        return {
            'hot_main': hot_main,
            'cold_main': cold_main,
            'hot_mega': hot_mega,
            'cold_mega': cold_mega,
            'chi2_results': {
                'main': (chi2_main, p_main),
                'mega': (chi2_mega, p_mega)
            }
        }
    
    def _overdue_analysis(self):
        """Analyze numbers that haven't appeared recently"""
        print(f"\\nOverdue Analysis (last 50 draws):")
        
        # Get last 50 draws
        recent_draws = self.df.tail(50)
        recent_main_numbers = []
        for numbers in recent_draws['numbers']:
            recent_main_numbers.extend(numbers)
        recent_mega_balls = recent_draws['mega_ball'].tolist()
        
        # Find overdue numbers
        overdue_main = []
        overdue_mega = []
        
        for num in range(1, 71):
            if num not in recent_main_numbers:
                # Find last appearance
                last_appearance = None
                for i, row in self.df[::-1].iterrows():
                    if num in row['numbers']:
                        last_appearance = row['draw_date']
                        break
                
                if last_appearance:
                    days_ago = (self.df['draw_date'].max() - last_appearance).days
                    overdue_main.append((num, days_ago))
        
        for num in range(1, 26):
            if num not in recent_mega_balls:
                # Find last appearance
                last_appearance = None
                for i, row in self.df[::-1].iterrows():
                    if row['mega_ball'] == num:
                        last_appearance = row['draw_date']
                        break
                
                if last_appearance:
                    days_ago = (self.df['draw_date'].max() - last_appearance).days
                    overdue_mega.append((num, days_ago))
        
        print("  Overdue main numbers (not in last 50 draws):")
        for num, days in sorted(overdue_main, key=lambda x: x[1], reverse=True)[:10]:
            print(f"    {num:2d}: {days:3d} days ago")
        
        print("  Overdue mega balls (not in last 50 draws):")
        for num, days in sorted(overdue_mega, key=lambda x: x[1], reverse=True)[:5]:
            print(f"    {num:2d}: {days:3d} days ago")
    
    def _plot_frequency_analysis(self, main_freq, mega_freq):
        """Create frequency analysis plots"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Main numbers frequency
        numbers = list(range(1, 71))
        frequencies = [main_freq.get(i, 0) for i in numbers]
        expected = len(self.all_main_numbers) / 70
        
        ax1.bar(numbers, frequencies, alpha=0.7, color='skyblue')
        ax1.axhline(y=expected, color='red', linestyle='--', label=f'Expected ({expected:.1f})')
        ax1.set_title('Main Numbers Frequency (1-70)')
        ax1.set_xlabel('Number')
        ax1.set_ylabel('Frequency')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Mega ball frequency
        mega_numbers = list(range(1, 26))
        mega_frequencies = [mega_freq.get(i, 0) for i in mega_numbers]
        expected_mega = len(self.all_mega_balls) / 25
        
        ax2.bar(mega_numbers, mega_frequencies, alpha=0.7, color='lightcoral')
        ax2.axhline(y=expected_mega, color='red', linestyle='--', label=f'Expected ({expected_mega:.1f})')
        ax2.set_title('Mega Ball Frequency (1-25)')
        ax2.set_xlabel('Number')
        ax2.set_ylabel('Frequency')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Deviation from expected
        deviations = [(freq - expected) / expected * 100 for freq in frequencies]
        ax3.bar(numbers, deviations, alpha=0.7, 
               color=['red' if d < 0 else 'green' for d in deviations])
        ax3.axhline(y=0, color='black', linestyle='-', alpha=0.5)
        ax3.set_title('Main Numbers: Deviation from Expected (%)')
        ax3.set_xlabel('Number')
        ax3.set_ylabel('Deviation (%)')
        ax3.grid(True, alpha=0.3)
        
        # Mega ball deviation
        mega_deviations = [(freq - expected_mega) / expected_mega * 100 for freq in mega_frequencies]
        ax4.bar(mega_numbers, mega_deviations, alpha=0.7,
               color=['red' if d < 0 else 'green' for d in mega_deviations])
        ax4.axhline(y=0, color='black', linestyle='-', alpha=0.5)
        ax4.set_title('Mega Ball: Deviation from Expected (%)')
        ax4.set_xlabel('Number')
        ax4.set_ylabel('Deviation (%)')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('lottery_frequency_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _plot_pattern_analysis(self, patterns):
        """Create pattern analysis plots"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Pattern frequencies
        pattern_names = ['Consecutive\\nPairs', 'Consecutive\\nTriplets', 'All Even', 'All Odd', 
                        'Mostly Low\\n(≤35)', 'Mostly High\\n(>35)']
        pattern_counts = [patterns['consecutive_pairs'], patterns['consecutive_triplets'],
                         patterns['all_even'], patterns['all_odd'],
                         patterns['mostly_low'], patterns['mostly_high']]
        
        ax1.bar(pattern_names, pattern_counts, alpha=0.7, color='lightgreen')
        ax1.set_title('Number Patterns Frequency')
        ax1.set_ylabel('Count')
        ax1.tick_params(axis='x', rotation=45)
        for i, v in enumerate(pattern_counts):
            ax1.text(i, v + 1, str(v), ha='center', va='bottom')
        
        # Sum distribution
        sum_ranges = sorted(patterns['sum_ranges'].keys(), key=lambda x: int(x.split('-')[0]))
        sum_counts = [patterns['sum_ranges'][r] for r in sum_ranges]
        
        ax2.bar(sum_ranges, sum_counts, alpha=0.7, color='orange')
        ax2.set_title('Sum Distribution')
        ax2.set_xlabel('Sum Range')
        ax2.set_ylabel('Count')
        ax2.tick_params(axis='x', rotation=45)
        
        # Even/Odd distribution
        even_odd_data = []
        for _, row in self.df.iterrows():
            even_count = sum(1 for n in row['numbers'] if n % 2 == 0)
            even_odd_data.append(even_count)
        
        ax3.hist(even_odd_data, bins=range(6), alpha=0.7, color='purple', edgecolor='black')
        ax3.set_title('Even Numbers per Draw Distribution')
        ax3.set_xlabel('Number of Even Numbers')
        ax3.set_ylabel('Frequency')
        ax3.set_xticks(range(6))
        
        # Number range distribution
        range_data = []
        for _, row in self.df.iterrows():
            number_range = max(row['numbers']) - min(row['numbers'])
            range_data.append(number_range)
        
        ax4.hist(range_data, bins=20, alpha=0.7, color='teal', edgecolor='black')
        ax4.set_title('Number Range Distribution')
        ax4.set_xlabel('Range (Max - Min)')
        ax4.set_ylabel('Frequency')
        
        plt.tight_layout()
        plt.savefig('lottery_pattern_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _plot_temporal_analysis(self, yearly_stats, dow_stats, monthly_stats):
        """Create temporal analysis plots"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Yearly trends
        ax1.plot(yearly_stats['year'], yearly_stats['avg_main_number'], 
                marker='o', linewidth=2, markersize=6, color='blue')
        ax1.set_title('Average Main Number by Year')
        ax1.set_xlabel('Year')
        ax1.set_ylabel('Average Main Number')
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # Draws per year
        ax2.bar(yearly_stats['year'], yearly_stats['draw_count'], alpha=0.7, color='green')
        ax2.set_title('Number of Draws per Year')
        ax2.set_xlabel('Year')
        ax2.set_ylabel('Number of Draws')
        ax2.tick_params(axis='x', rotation=45)
        
        # Day of week
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_ordered = dow_stats.reindex(days_order)
        
        ax3.bar(range(len(days_order)), dow_ordered['draw_date'], alpha=0.7, color='orange')
        ax3.set_title('Draws by Day of Week')
        ax3.set_xlabel('Day of Week')
        ax3.set_ylabel('Number of Draws')
        ax3.set_xticks(range(len(days_order)))
        ax3.set_xticklabels([day[:3] for day in days_order], rotation=45)
        
        # Monthly average
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        ax4.plot(range(1, 13), monthly_stats['numbers'], marker='o', 
                linewidth=2, markersize=6, color='red', label='Main Numbers')
        ax4.plot(range(1, 13), monthly_stats['mega_ball'], marker='s', 
                linewidth=2, markersize=6, color='purple', label='Mega Ball')
        ax4.set_title('Average Numbers by Month')
        ax4.set_xlabel('Month')
        ax4.set_ylabel('Average Number')
        ax4.set_xticks(range(1, 13))
        ax4.set_xticklabels(months, rotation=45)
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('lottery_temporal_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _plot_statistical_analysis(self, main_freq, mega_freq, expected_main, expected_mega):
        """Create statistical analysis plots"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Q-Q plot for main numbers
        from scipy import stats
        main_counts = [main_freq.get(i, 0) for i in range(1, 71)]
        stats.probplot(main_counts, dist="norm", plot=ax1)
        ax1.set_title('Q-Q Plot: Main Numbers Distribution')
        ax1.grid(True, alpha=0.3)
        
        # Histogram of main number frequencies
        ax2.hist(main_counts, bins=15, alpha=0.7, color='skyblue', edgecolor='black')
        ax2.axvline(expected_main, color='red', linestyle='--', linewidth=2, label='Expected')
        ax2.set_title('Distribution of Main Number Frequencies')
        ax2.set_xlabel('Frequency')
        ax2.set_ylabel('Count of Numbers')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Mega ball frequency distribution
        mega_counts = [mega_freq.get(i, 0) for i in range(1, 26)]
        ax3.hist(mega_counts, bins=10, alpha=0.7, color='lightcoral', edgecolor='black')
        ax3.axvline(expected_mega, color='red', linestyle='--', linewidth=2, label='Expected')
        ax3.set_title('Distribution of Mega Ball Frequencies')
        ax3.set_xlabel('Frequency')
        ax3.set_ylabel('Count of Numbers')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # Recent vs historical frequency
        recent_draws = self.df.tail(300)  # Last 300 draws
        recent_main = []
        for numbers in recent_draws['numbers']:
            recent_main.extend(numbers)
        recent_freq = Counter(recent_main)
        
        historical_freq = Counter(self.all_main_numbers[:-len(recent_main)])
        
        numbers = list(range(1, 71))
        recent_counts = [recent_freq.get(i, 0) for i in numbers]
        historical_counts = [historical_freq.get(i, 0) for i in numbers]
        
        # Normalize to compare
        recent_normalized = [c / len(recent_main) * 70 for c in recent_counts]
        historical_normalized = [c / len(historical_freq) * 70 for c in historical_counts]
        
        ax4.scatter(historical_normalized, recent_normalized, alpha=0.6, s=30)
        ax4.plot([0, 2.5], [0, 2.5], 'r--', label='Perfect correlation')
        ax4.set_title('Recent vs Historical Frequency (Normalized)')
        ax4.set_xlabel('Historical Frequency (Normalized)')
        ax4.set_ylabel('Recent Frequency (Normalized)')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('lottery_statistical_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_predictions(self, method='combined'):
        """Generate predictions based on different methods"""
        print("\\n" + "="*50)
        print("PREDICTION GENERATION")
        print("="*50)
        
        predictions = {}
        
        # Method 1: Hot numbers (most frequent)
        main_freq = Counter(self.all_main_numbers)
        mega_freq = Counter(self.all_mega_balls)
        
        hot_main = [num for num, _ in main_freq.most_common(10)]
        hot_mega = [num for num, _ in mega_freq.most_common(5)]
        
        predictions['hot_numbers'] = {
            'main': sorted(hot_main[:5]),
            'mega': hot_mega[0],
            'description': 'Based on most frequent numbers'
        }
        
        # Method 2: Cold numbers (least frequent, due for appearance)
        cold_main = [num for num, _ in main_freq.most_common()[-10:]]
        cold_mega = [num for num, _ in mega_freq.most_common()[-5:]]
        
        predictions['cold_numbers'] = {
            'main': sorted(cold_main[:5]),
            'mega': cold_mega[0],
            'description': 'Based on least frequent numbers'
        }
        
        # Method 3: Balanced approach (mix of hot and cold)
        balanced_main = hot_main[:3] + cold_main[:2]
        
        predictions['balanced'] = {
            'main': sorted(balanced_main),
            'mega': hot_mega[1],  # Second most frequent
            'description': 'Mix of hot and cold numbers'
        }
        
        # Method 4: Random (control group)
        np.random.seed(42)
        random_main = sorted(np.random.choice(range(1, 71), 5, replace=False).tolist())
        random_mega = np.random.choice(range(1, 26))
        
        predictions['random'] = {
            'main': random_main,
            'mega': int(random_mega),
            'description': 'Random selection for comparison'
        }
        
        print("\\nPrediction Methods:")
        for method, pred in predictions.items():
            main_str = '-'.join([f"{n:02d}" for n in pred['main']])
            print(f"  {method.upper()}: {main_str} | MB: {pred['mega']:02d}")
            print(f"    {pred['description']}")
            print()
        
        return predictions
    
    def run_full_analysis(self):
        """Run all analysis methods"""
        print("WASHINGTON STATE MEGA MILLIONS LOTTERY ANALYSIS")
        print("=" * 60)
        
        # Run all analyses
        main_freq, mega_freq = self.frequency_analysis()
        patterns = self.pattern_analysis()
        yearly_stats, dow_stats, monthly_stats = self.temporal_analysis()
        statistical_results = self.statistical_analysis()
        predictions = self.generate_predictions()
        
        # Generate summary report
        self._generate_summary_report(main_freq, mega_freq, patterns, statistical_results)
        
        return {
            'frequency': (main_freq, mega_freq),
            'patterns': patterns,
            'temporal': (yearly_stats, dow_stats, monthly_stats),
            'statistical': statistical_results,
            'predictions': predictions
        }
    
    def _generate_summary_report(self, main_freq, mega_freq, patterns, statistical_results):
        """Generate a summary report"""
        print("\\n" + "="*60)
        print("EXECUTIVE SUMMARY")
        print("="*60)
        
        total_draws = len(self.df)
        date_range = f"{self.df['draw_date'].min().date()} to {self.df['draw_date'].max().date()}"
        
        print(f"\\nDataset Overview:")
        print(f"  Total drawings analyzed: {total_draws}")
        print(f"  Date range: {date_range}")
        print(f"  Years covered: {len(self.df['year'].unique())}")
        
        print(f"\\nKey Findings:")
        
        # Most/least frequent numbers
        most_frequent_main = main_freq.most_common(1)[0]
        least_frequent_main = main_freq.most_common()[-1]
        most_frequent_mega = mega_freq.most_common(1)[0]
        
        print(f"  Most frequent main number: {most_frequent_main[0]} ({most_frequent_main[1]} times)")
        print(f"  Least frequent main number: {least_frequent_main[0]} ({least_frequent_main[1]} times)")
        print(f"  Most frequent mega ball: {most_frequent_mega[0]} ({most_frequent_mega[1]} times)")
        
        # Pattern insights
        consecutive_rate = patterns['consecutive_pairs'] / total_draws * 100
        print(f"  Consecutive pairs appear in {consecutive_rate:.1f}% of draws")
        
        # Statistical randomness
        p_main = statistical_results['chi2_results']['main'][1]
        p_mega = statistical_results['chi2_results']['mega'][1]
        
        print(f"  Statistical randomness test:")
        print(f"    Main numbers: {'PASS' if p_main > 0.05 else 'FAIL'} (p={p_main:.4f})")
        print(f"    Mega balls: {'PASS' if p_mega > 0.05 else 'FAIL'} (p={p_mega:.4f})")
        
        print(f"\\nConclusion:")
        if p_main > 0.05 and p_mega > 0.05:
            print("  The lottery appears to be operating with proper randomness.")
            print("  No significant deviations from expected random distribution detected.")
        else:
            print("  Some statistical anomalies detected, but this could be due to sample size")
            print("  or natural variation in a truly random system.")
        
        print(f"\\nRecommendation:")
        print("  While patterns exist in historical data, lottery drawings are independent events.")
        print("  Past results do not influence future outcomes.")
        print("  Play responsibly and within your means.")

if __name__ == "__main__":
    # Run the complete analysis
    analyzer = MegaMillionsAnalyzer()
    results = analyzer.run_full_analysis()
