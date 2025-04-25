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
        self.chercheur_name = chercheur_name  # Approximate name used for searching
        self.real_name = None  # Will be extracted from scraping results
        self.chercheur = None
        self.workflow = UpdateWorkflow()
        
        # Check if researcher already exists in database
        self._check_researcher()
        
    def _check_researcher(self):
        """Check if researcher exists in the database."""
        try:
            if self.chercheur_id is not None:
                try:
                    self.chercheur = Chercheur.objects.get(chercheur_id=self.chercheur_id)
                    logger.info(f"Found researcher by ID: {self.chercheur.nom_complet}")
                except Chercheur.DoesNotExist:
                    logger.info(f"Researcher with ID {self.chercheur_id} not found, will be created after scraping")
            elif self.chercheur_name is not None:
                try:
                    self.chercheur = Chercheur.objects.get(nom_complet=self.chercheur_name)
                    self.chercheur_id = self.chercheur.chercheur_id
                    logger.info(f"Found researcher by name: {self.chercheur_name}")
                except Chercheur.DoesNotExist:
                    logger.info(f"Researcher with name {self.chercheur_name} not found, will be created after scraping")
        except Exception as e:
            logger.error(f"Error checking researcher: {str(e)}")
    
    def extract_real_name_from_excel(self, excel_file):
        """
        Extract the real researcher name from the Excel file after scraping.
        
        Args:
            excel_file: Path to the Excel file with scraping results
            
        Returns:
            The real name of the researcher or None if not found
        """
        try:
            # Read the chercheur sheet
            df = pd.read_excel(excel_file, sheet_name="chercheur")
            
            if 'nom_complet' in df.columns and not df.empty:
                # For simplicity, we'll take the first name found
                # This assumes that the Excel file contains data for only one researcher
                self.real_name = df['nom_complet'].iloc[0]
                logger.info(f"Extracted real name from Excel: {self.real_name}")
                return self.real_name
            else:
                logger.warning("Could not find real name in Excel file")
                return None
        except Exception as e:
            logger.error(f"Error extracting real name from Excel: {str(e)}")
            return None
    
    def modify_excel_chercheur_id(self, excel_file):
        """
        Modifies the Excel file to update chercheur_id in both chercheur and publication sheets
        to match the ID provided during initialization, and extracts the real name.
        
        Args:
            excel_file: Path to the Excel file to modify
            
        Returns:
            Path to the modified Excel file
        """
        logger.info(f"Modifying Excel file to use chercheur_id: {self.chercheur_id}")
        
        # First, extract the real name from the Excel file
        self.extract_real_name_from_excel(excel_file)
        
        # If we couldn't extract a real name, use the approximate name as fallback
        if not self.real_name:
            self.real_name = self.chercheur_name
            logger.warning(f"Using approximate name as real name: {self.real_name}")
        
        # Create a new filename for the modified Excel file
        file_dir = os.path.dirname(excel_file)
        file_name = os.path.basename(excel_file)
        file_base, file_ext = os.path.splitext(file_name)
        modified_file = os.path.join(file_dir, f"{file_base}_modified{file_ext}")
        
        # Create an Excel writer to save all modified sheets
        excel_writer = pd.ExcelWriter(modified_file, engine='openpyxl')
        
        # Read all sheets from the Excel file
        excel_file_obj = pd.ExcelFile(excel_file)
        sheet_names = excel_file_obj.sheet_names
        
        # Process each sheet
        for sheet_name in sheet_names:
            df = pd.read_excel(excel_file_obj, sheet_name=sheet_name)
            
            # Modify chercheur sheet
            if sheet_name == "chercheur":
                # Update all chercheur_id values to our provided ID
                df['chercheur_id'] = self.chercheur_id
                logger.info(f"Updated chercheur_id in chercheur sheet to {self.chercheur_id}")
            
            # Modify publication sheet
            elif sheet_name == "publication":
                if 'chercheur_id' in df.columns:
                    # Update all publications to use our chercheur_id
                    df['chercheur_id'] = self.chercheur_id
                    logger.info(f"Updated all publications to use chercheur_id: {self.chercheur_id}")
                else:
                    logger.warning("No chercheur_id column found in publication sheet")
            
            # Save the modified dataframe to the new Excel file
            df.to_excel(excel_writer, sheet_name=sheet_name, index=False)
        
        # Save and close the Excel writer
        excel_writer.close()
        
        logger.info(f"Excel file modified and saved as: {modified_file}")
        return modified_file
    
    def create_or_update_researcher(self):
        """
        Create or update the researcher in the database using the real name
        extracted from scraping results and the provided chercheur_id.
        """
        if not self.real_name:
            logger.error("Cannot create/update researcher: real name not extracted yet")
            return False
        
        try:
            # Try to find an existing researcher with this ID
            try:
                chercheur = Chercheur.objects.get(chercheur_id=self.chercheur_id)
                # Update the name if found
                chercheur.nom_complet = self.real_name
                chercheur.save()
                logger.info(f"Updated existing researcher with ID {self.chercheur_id} to name {self.real_name}")
            except Chercheur.DoesNotExist:
                # Create a new researcher if not found
                chercheur = Chercheur.objects.create(
                    chercheur_id=self.chercheur_id,
                    nom_complet=self.real_name
                )
                logger.info(f"Created new researcher with ID {self.chercheur_id} and name {self.real_name}")
            
            self.chercheur = chercheur
            return True
        except Exception as e:
            logger.error(f"Error creating/updating researcher: {str(e)}")
            return False
    
    def run_scraping(self):
        """Run the scraping process for a single researcher using the approximate name."""
        try:
            # Create a list with just this researcher's approximate name
            researcher_names = [self.chercheur_name]
            
            logger.info(f"Starting scraping for researcher with approximate name: {self.chercheur_name}")
            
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
            # This will also extract the real name
            modified_file = self.modify_excel_chercheur_id(classified_file)
            
            # Create or update the researcher in the database with the real name
            if not self.create_or_update_researcher():
                return {
                    'status': 'error',
                    'message': 'Failed to create or update researcher in database'
                }
            
            # Update the workflow's classified_file to use the modified file
            self.workflow.classified_file = modified_file
            
            # Now update the database with the modified Excel file
            self.workflow.update_database()
            
            return {
                'status': 'success',
                'message': f'Successfully scraped and updated data for researcher: {self.real_name} (ID: {self.chercheur_id})',
                'files': {
                    'gs_file': gs_file,
                    'dblp_file': dblp_file,
                    'merged_file': merged_file,
                    'original_file': classified_file,
                    'modified_file': modified_file
                },
                'researcher': {
                    'id': self.chercheur_id,
                    'name': self.real_name,
                    'approximate_name': self.chercheur_name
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
    
    Args:
        chercheur_id: The ID to use for the researcher in the database
        chercheur_name: The approximate name to use for searching/scraping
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