import os
import logging
import pandas as pd
from django.conf import settings
from accounts.models import Chercheur
from publications.scraping.update_workflow import UpdateWorkflow

logger = logging.getLogger(__name__)

class SingleResearcherScraper:
    """
    Class that handles scraping and updating data for a single researcher.
    This is a modified version of the UpdateWorkflow class that works with just one researcher
    and modifies the Excel file to use the correct chercheur_id before updating the database.
    """
    
    def __init__(self, chercheur_id=None, chercheur_name=None):
        """Initialize the scraper with either a researcher ID or name."""
        if chercheur_id is None and chercheur_name is None:
            raise ValueError("Either chercheur_id or chercheur_name must be provided")
        
        self.chercheur_id = chercheur_id
        self.chercheur_name = chercheur_name
        self.chercheur = None
        self.workflow = UpdateWorkflow()
        
        # Get the researcher from the database to ensure we have both ID and name
        self._get_researcher()
        
    def _get_researcher(self):
        """Get the researcher from the database."""
        try:
            if self.chercheur_id is not None:
                self.chercheur = Chercheur.objects.get(chercheur_id=self.chercheur_id)
                self.chercheur_name = self.chercheur.nom_complet
                logger.info(f"Found researcher by ID: {self.chercheur_name}")
            elif self.chercheur_name is not None:
                self.chercheur = Chercheur.objects.get(nom_complet=self.chercheur_name)
                self.chercheur_id = self.chercheur.chercheur_id
                logger.info(f"Found researcher by name: {self.chercheur_name}")
        except Chercheur.DoesNotExist:
            if self.chercheur_id:
                logger.error(f"Researcher with ID {self.chercheur_id} not found")
            else:
                logger.error(f"Researcher with name {self.chercheur_name} not found")
            self.chercheur = None
    
    def modify_excel_chercheur_id(self, excel_file):
        """
        Modifies the Excel file to update chercheur_id in both chercheur and publication sheets
        to match the ID of the newly created researcher.
        
        Args:
            excel_file: Path to the Excel file to modify
            
        Returns:
            Path to the modified Excel file
        """
        logger.info(f"Modifying Excel file to use chercheur_id: {self.chercheur_id}")
        
        # Create a new filename for the modified Excel file
        file_dir = os.path.dirname(excel_file)
        file_name = os.path.basename(excel_file)
        file_base, file_ext = os.path.splitext(file_name)
        modified_file = os.path.join(file_dir, f"{file_base}_modified{file_ext}")
        
        # Create an Excel writer to save all modified sheets
        excel_writer = pd.ExcelWriter(modified_file, engine='openpyxl')
        
        # Read all sheets from the Excel file
        excel_file = pd.ExcelFile(excel_file)
        sheet_names = excel_file.sheet_names
        
        # Process each sheet
        for sheet_name in sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            # Modify chercheur sheet
            if sheet_name == "chercheur":
                # Find the row for this researcher by name
                mask = df['nom_complet'] == self.chercheur_name
                if mask.any():
                    # Update chercheur_id for this researcher
                    df.loc[mask, 'chercheur_id'] = self.chercheur_id
                    logger.info(f"Updated chercheur_id in chercheur sheet for {self.chercheur_name}")
                else:
                    logger.warning(f"Researcher {self.chercheur_name} not found in chercheur sheet")
            
            # Modify publication sheet
            elif sheet_name == "publication":
                # Find publications for this researcher by name
                if 'nom_complet' in df.columns:
                    mask = df['nom_complet'] == self.chercheur_name
                    if mask.any():
                        # Update chercheur_id for all publications of this researcher
                        df.loc[mask, 'chercheur_id'] = self.chercheur_id
                        logger.info(f"Updated chercheur_id in publication sheet for {self.chercheur_name} using nom_complet")
                    else:
                        logger.warning(f"No publications found for {self.chercheur_name} in publication sheet")
                # If nom_complet column doesn't exist, try to find publications by old chercheur_id
                elif 'chercheur_id' in df.columns:
                    # Get the old chercheur_id from the chercheur sheet
                    chercheur_df = pd.read_excel(excel_file, sheet_name="chercheur")
                    old_id_mask = chercheur_df['nom_complet'] == self.chercheur_name
                    if old_id_mask.any():
                        old_chercheur_id = chercheur_df.loc[old_id_mask, 'chercheur_id'].iloc[0]
                        # Update chercheur_id for all publications with the old ID
                        mask = df['chercheur_id'] == old_chercheur_id
                        if mask.any():
                            df.loc[mask, 'chercheur_id'] = self.chercheur_id
                            logger.info(f"Updated chercheur_id in publication sheet from {old_chercheur_id} to {self.chercheur_id}")
                        else:
                            logger.warning(f"No publications found with old chercheur_id {old_chercheur_id}")
                    else:
                        logger.warning(f"Could not find old chercheur_id for {self.chercheur_name}")
                else:
                    logger.warning("Could not update chercheur_id in publication sheet: no suitable column found")
            
            # Save the modified dataframe to the new Excel file
            df.to_excel(excel_writer, sheet_name=sheet_name, index=False)
        
        # Save and close the Excel writer
        excel_writer.close()
        
        logger.info(f"Excel file modified and saved as: {modified_file}")
        return modified_file
    
    def run_scraping(self):
        """Run the scraping process for a single researcher."""
        if not self.chercheur:
            return {
                'status': 'error',
                'message': f'Researcher not found with ID {self.chercheur_id} or name {self.chercheur_name}'
            }
        
        try:
            # Create a list with just this researcher
            researcher_names = [self.chercheur_name]
            
            logger.info(f"Starting scraping for researcher: {self.chercheur_name}")
            
            # Run the Google Scholar scraping
            self.workflow.run_scraping_gs(researcher_names)
            
            # Run the DBLP scraping
            self.workflow.run_scraping_dblp(researcher_names)
            
            # Run the merging of data
            self.workflow.run_merging()
            
            # Run the classification of publications
            self.workflow.run_classement()
            
            # Get the file paths from the workflow
            gs_file = self.workflow.gs_file
            dblp_file = self.workflow.dblp_file
            merged_file = self.workflow.merged_file
            classified_file = self.workflow.classified_file
            
            # Modify the Excel file to update chercheur_id before database update
            modified_file = self.modify_excel_chercheur_id(classified_file)
            
            # Update the workflow's classified_file to use the modified file
            self.workflow.classified_file = modified_file
            
            # Now update the database with the modified Excel file
            self.workflow.update_database()
            
            return {
                'status': 'success',
                'message': f'Successfully scraped and updated data for researcher: {self.chercheur_name}',
                'files': {
                    'gs_file': gs_file,
                    'dblp_file': dblp_file,
                    'merged_file': merged_file,
                    'original_file': classified_file,
                    'modified_file': modified_file
                }
            }
            
        except Exception as e:
            logger.error(f"Error during scraping for researcher {self.chercheur_name}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Error during scraping: {str(e)}'
            }


def scrape_researcher(chercheur_id=None, chercheur_name=None):
    """
    Convenience function to scrape a single researcher by ID or name.
    Returns a dictionary with the status and message.
    """
    try:
        scraper = SingleResearcherScraper(chercheur_id=chercheur_id, chercheur_name=chercheur_name)
        return scraper.run_scraping()
    except Exception as e:
        logger.error(f"Error initializing scraper: {str(e)}")
        return {
            'status': 'error',
            'message': f'Error initializing scraper: {str(e)}'
        }
